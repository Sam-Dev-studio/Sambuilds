import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { createHash, timingSafeEqual } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { openDb } from './db.js';

export const SERVICES = { consultation: 'Consultation', checkup: 'Check-up', followup: 'Follow-up' };
export const TIMES = ['09:00', '10:00', '11:00', '13:00', '14:00', '15:00', '16:00'];

// Only these files are ever served, so request paths never touch the filesystem.
const FILES = {
  '/': ['index.html', 'text/html'],
  '/admin': ['admin.html', 'text/html'],
  '/app.js': ['app.js', 'text/javascript'],
  '/admin.js': ['admin.js', 'text/javascript'],
  '/style.css': ['style.css', 'text/css'],
};

const HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'no-referrer',
  'Content-Security-Policy': "default-src 'self'; frame-ancestors 'none'; base-uri 'none'",
};

class HttpError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

function send(res, status, body, type = 'application/json') {
  res.writeHead(status, { ...HEADERS, 'Content-Type': `${type}; charset=utf-8`, 'Cache-Control': 'no-store' });
  res.end(type === 'application/json' ? JSON.stringify(body) : body);
}

async function readJson(req) {
  if (!req.headers['content-type']?.startsWith('application/json')) throw new HttpError(415, 'Send JSON.');
  let size = 0;
  const chunks = [];
  for await (const chunk of req) {
    size += chunk.length;
    if (size > 4096) throw new HttpError(413, 'Request too large.');
    chunks.push(chunk);
  }
  try {
    return JSON.parse(Buffer.concat(chunks));
  } catch {
    throw new HttpError(400, 'Invalid JSON.');
  }
}

/** True for a real weekday from today up to 90 days ahead (UTC). */
export function isBookable(day, now = new Date()) {
  if (typeof day !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(day)) return false;
  const date = new Date(`${day}T00:00:00Z`);
  if (Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== day) return false;
  const today = new Date(now.toISOString().slice(0, 10));
  const ahead = (date - today) / 86_400_000;
  return ahead >= 0 && ahead <= 90 && date.getUTCDay() % 6 !== 0;
}

function validate(input) {
  const text = (value) => (typeof value === 'string' ? value.trim() : '');
  const booking = {
    service: text(input?.service),
    day: text(input?.day),
    time: text(input?.time),
    name: text(input?.name),
    email: text(input?.email).toLowerCase(),
  };
  if (!Object.hasOwn(SERVICES, booking.service)) throw new HttpError(422, 'Choose a service.');
  if (!isBookable(booking.day)) throw new HttpError(422, 'Choose a weekday in the next 90 days.');
  if (!TIMES.includes(booking.time)) throw new HttpError(422, 'Choose an available time.');
  if (booking.name.length < 2 || booking.name.length > 80) throw new HttpError(422, 'Enter your name.');
  if (booking.email.length > 120 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(booking.email))
    throw new HttpError(422, 'Enter a valid email.');
  return booking;
}

const digest = (value) => createHash('sha256').update(value).digest();

/** Fixed-window limiter, per client address. */
function limiter(max, windowMs) {
  const hits = new Map();
  return (key) => {
    const now = Date.now();
    if (hits.size > 10_000) hits.clear();
    const entry = hits.get(key);
    if (!entry || now > entry.reset) {
      hits.set(key, { count: 1, reset: now + windowMs });
      return true;
    }
    return ++entry.count <= max;
  };
}

export function createApp({ db, adminToken, maxWrites = 20 }) {
  const allow = limiter(maxWrites, 60_000);
  const insert = db.prepare('INSERT INTO bookings (service, day, time, name, email) VALUES (?, ?, ?, ?, ?)');
  const taken = db.prepare('SELECT time FROM bookings WHERE day = ?');
  const all = db.prepare('SELECT * FROM bookings ORDER BY day, time');
  const cancel = db.prepare('DELETE FROM bookings WHERE id = ?');

  function requireAdmin(req) {
    if (!allow(`admin:${req.socket.remoteAddress}`)) throw new HttpError(429, 'Too many requests.');
    const given = req.headers.authorization ?? '';
    if (!adminToken || !timingSafeEqual(digest(given), digest(`Bearer ${adminToken}`)))
      throw new HttpError(401, 'Not authorised.');
  }

  async function route(req, res) {
    const url = new URL(req.url, 'http://localhost');
    const { pathname } = url;

    if (req.method === 'GET' && Object.hasOwn(FILES, pathname)) {
      const [file, type] = FILES[pathname];
      return send(res, 200, await readFile(new URL(`./public/${file}`, import.meta.url)), type);
    }
    if (req.method === 'GET' && pathname === '/api/health') return send(res, 200, { ok: true });
    if (req.method === 'GET' && pathname === '/api/services') return send(res, 200, SERVICES);
    if (req.method === 'GET' && pathname === '/api/slots') {
      const day = url.searchParams.get('day');
      if (!isBookable(day)) throw new HttpError(422, 'Choose a weekday in the next 90 days.');
      const used = new Set(taken.all(day).map((row) => row.time));
      return send(res, 200, TIMES.filter((time) => !used.has(time)));
    }
    if (req.method === 'POST' && pathname === '/api/bookings') {
      if (!allow(`book:${req.socket.remoteAddress}`)) throw new HttpError(429, 'Too many requests.');
      const b = validate(await readJson(req));
      try {
        const { lastInsertRowid } = insert.run(b.service, b.day, b.time, b.name, b.email);
        return send(res, 201, { id: Number(lastInsertRowid), day: b.day, time: b.time });
      } catch (error) {
        if (String(error.message).includes('UNIQUE')) throw new HttpError(409, 'That time was just taken.');
        throw error;
      }
    }
    if (req.method === 'GET' && pathname === '/api/bookings') {
      requireAdmin(req);
      return send(res, 200, all.all());
    }
    const match = pathname.match(/^\/api\/bookings\/(\d{1,12})$/);
    if (req.method === 'DELETE' && match) {
      requireAdmin(req);
      if (!cancel.run(Number(match[1])).changes) throw new HttpError(404, 'No such booking.');
      return send(res, 200, { ok: true });
    }
    throw new HttpError(404, 'Not found.');
  }

  return createServer((req, res) => {
    route(req, res).catch((error) => {
      if (!error.status) console.error(error);
      send(res, error.status ?? 500, { error: error.status ? error.message : 'Something went wrong.' });
    });
  });
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const port = Number(process.env.PORT ?? 3000);
  const db = openDb(process.env.DB_PATH ?? 'frontdesk.db');
  if (!process.env.ADMIN_TOKEN) console.warn('ADMIN_TOKEN is not set: the admin API is disabled.');
  createApp({ db, adminToken: process.env.ADMIN_TOKEN })
    .listen(port, () => console.log(`Frontdesk on http://localhost:${port}`));
}
