import test from 'node:test';
import assert from 'node:assert/strict';
import { createApp, isBookable } from './server.js';
import { openDb } from './db.js';

function nextWeekday() {
  const date = new Date(Date.now() + 86_400_000);
  while (date.getUTCDay() % 6 === 0) date.setUTCDate(date.getUTCDate() + 1);
  return date.toISOString().slice(0, 10);
}

async function start(t, options = {}) {
  const server = createApp({ db: openDb(':memory:'), adminToken: 'test-token', ...options });
  await new Promise((done) => server.listen(0, done));
  t.after(() => new Promise((done) => server.close(done)));
  const base = `http://localhost:${server.address().port}`;
  const book = (extra = {}) => fetch(`${base}/api/bookings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ service: 'checkup', day: nextWeekday(), time: '09:00', name: 'Test Person', email: 'test@example.com', ...extra }),
  });
  return { base, book };
}

const admin = { headers: { Authorization: 'Bearer test-token' } };

test('a booked slot disappears and cannot be booked twice', async (t) => {
  const { base, book } = await start(t);
  assert.equal((await book()).status, 201);
  assert.equal((await book()).status, 409);
  const slots = await (await fetch(`${base}/api/slots?day=${nextWeekday()}`)).json();
  assert.ok(!slots.includes('09:00'));
});

test('bad input is rejected', async (t) => {
  const { book } = await start(t);
  for (const extra of [{ service: 'toString' }, { day: '2020-01-01' }, { time: '03:00' }, { name: 'x' }, { email: 'nope' }])
    assert.equal((await book(extra)).status, 422, JSON.stringify(extra));
});

test('oversized bodies are refused', async (t) => {
  const { book } = await start(t);
  assert.equal((await book({ name: 'x'.repeat(5000) })).status, 413);
});

test('bookings are private and can be cancelled by staff', async (t) => {
  const { base, book } = await start(t);
  const { id } = await (await book()).json();
  assert.equal((await fetch(`${base}/api/bookings`)).status, 401);
  assert.equal((await (await fetch(`${base}/api/bookings`, admin)).json()).length, 1);
  assert.equal((await fetch(`${base}/api/bookings/${id}`, { method: 'DELETE', ...admin })).status, 200);
});

test('admin API stays closed without a configured token', async (t) => {
  const { base } = await start(t, { adminToken: undefined });
  assert.equal((await fetch(`${base}/api/bookings`, { headers: { Authorization: 'Bearer undefined' } })).status, 401);
});

test('writes are rate limited', async (t) => {
  const { book } = await start(t, { maxWrites: 1 });
  await book();
  assert.equal((await book()).status, 429);
});

test('only listed files are served', async (t) => {
  const { base } = await start(t);
  assert.equal((await fetch(`${base}/..%2fserver.js`)).status, 404);
  assert.equal((await fetch(`${base}/server.js`)).status, 404);
});

test('weekends and impossible dates are not bookable', () => {
  const now = new Date('2026-03-02T12:00:00Z'); // a Monday
  assert.equal(isBookable('2026-03-03', now), true);
  assert.equal(isBookable('2026-03-07', now), false);
  assert.equal(isBookable('2026-02-30', now), false);
  assert.equal(isBookable('2026-09-01', now), false);
});
