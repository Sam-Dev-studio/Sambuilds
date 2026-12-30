# Frontdesk

A booking system with a web front end, REST API and SQLite database. No third-party packages: Node.js 22.13+ only.

## Run
```bash
ADMIN_TOKEN=choose-a-long-secret npm start
```
Open http://localhost:3000 to book, and http://localhost:3000/admin to manage bookings.

## API
| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/api/services` | public | Service list |
| GET | `/api/slots?day=YYYY-MM-DD` | public | Free times |
| POST | `/api/bookings` | public | Create a booking |
| GET | `/api/bookings` | bearer token | List bookings |
| DELETE | `/api/bookings/:id` | bearer token | Cancel a booking |
| GET | `/api/health` | public | Health check |

## Security
Parameterised SQL, server-side validation, a 4 KB body limit, per-address rate limiting, constant-time token comparison, a strict Content-Security-Policy and a database constraint that prevents double booking.

## Test
```bash
npm test
```

## Deploy
GitHub Pages only serves static files, so this needs a host that runs Node or Docker. Set `ADMIN_TOKEN`, mount a persistent disk at `/data`, and serve it over HTTPS. Behind a reverse proxy the rate limit is shared by all visitors, because it keys on the connecting address. It is a demo: a real deployment would also need a privacy notice and email confirmation.
