# Webhook Delivery Service

A production-grade webhook delivery system built with FastAPI, asyncpg, and PostgreSQL.

Register HTTP endpoints, send events, and the service guarantees delivery — with automatic retries, exponential backoff, HMAC payload signing, a dead-letter queue, and a live dashboard.

> The same infrastructure pattern used by Stripe, GitHub, and Shopify to send instant notifications between systems.

---

## What it does

When something happens in your app (an order, a signup, a payment), you send one event to this service. It delivers that event to every registered endpoint — instantly. If a destination server is down, it retries automatically, waiting longer each time (2s → 4s → 8s → up to 1 hour). If all retries fail, the event goes to a dead-letter queue where you can replay it manually.

Every delivery is signed with HMAC-SHA256 so receivers can verify the request is genuine.

---

## Live dashboard

![dashboard](https://i.imgur.com/placeholder.png)

Visit `http://localhost:8000/dashboard` to register endpoints, send events, and watch deliveries happen in real time.

---

## Stack

| Layer | Technology |
|-------|-----------|
| API | Python 3.11, FastAPI |
| Database | PostgreSQL 16 — JSONB, LISTEN/NOTIFY, partial indexes |
| Worker | asyncpg, httpx — event-driven via NOTIFY |
| Local setup | Docker Compose |

---

## Quick start

```bash
git clone https://github.com/YOUR_USERNAME/webhook-service
cd webhook-service
cp .env.example .env
docker compose up --build
```

- API: `http://localhost:8000`
- Dashboard: `http://localhost:8000/dashboard`
- API docs: `http://localhost:8000/docs`

---

## How it works

```
POST /events
     │
     ▼
PostgreSQL (INSERT → NOTIFY 'new_event')
     │
     ▼
Worker listener (LISTEN 'new_event')
     │
     ▼
Find matching endpoints → deliver via HTTP
     │
     ├── 2xx response  → mark delivered ✓
     │
     └── failure       → schedule retry (2^n seconds)
                               │
                         max retries hit
                               │
                               ▼
                        dead letter queue
```

The worker holds a dedicated PostgreSQL connection with `LISTEN new_event`. When an event is inserted, the database fires `NOTIFY` instantly — no polling delay, no wasted queries.

---

## API

### Register an endpoint

```bash
curl -X POST http://localhost:8000/endpoints \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://webhook.site/your-id",
    "description": "My endpoint",
    "event_types": ["order.created"]
  }'
```

Returns a `secret` — shown exactly once. Use it to verify incoming signatures.

### Send an event

```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "order.created",
    "payload": {"order_id": 123, "total": 49.99}
  }'
```

### Verify a delivery on the receiving end

Every delivery includes:
```
X-Webhook-Signature: sha256=<hmac>
X-Webhook-Timestamp: <unix timestamp>
```

```python
import hashlib, hmac, json

def verify(payload, secret, timestamp, signature):
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    expected = hmac.new(
        secret.encode(),
        f"{timestamp}.{body}".encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)
```

### Other endpoints

```
GET  /endpoints                       — list active endpoints
DEL  /endpoints/{id}                  — remove an endpoint
GET  /endpoints/{id}/stats            — hourly delivery stats (24h)
GET  /deliveries/dlq                  — list failed events
POST /deliveries/dlq/{id}/replay      — replay a failed event
```

---

## Database schema

```
endpoints           — registered URLs, secrets, event type filters
events              — inbound events (JSONB payload, status enum)
delivery_attempts   — every HTTP attempt, latency, next retry time
dead_letter_events  — events that exhausted all retry attempts
```

Key decisions:
- **Partial indexes** on `events WHERE status = 'pending'` — worker queries stay fast as the table grows to millions of rows
- **JSONB** payloads — flexible, queryable, no schema changes needed
- **LISTEN/NOTIFY** — zero-latency event dispatch, no polling
- **Soft deletes** on endpoints — delivery history is preserved
- **Raw SQL migrations** — no ORM magic, full visibility into what runs

---

## Running tests

```bash
docker compose exec api pytest tests/ -v
```

30 tests covering API routes, database behaviour, retry logic, and HMAC signing.

---

## Project structure

```
app/
  api/            # Route handlers — no SQL, no business logic
  services/       # Business logic — no SQL
  repositories/   # All database access — SQL lives here only
  models/         # Pydantic request/response schemas
  static/         # Dashboard UI
  config.py       # Settings from environment
  database.py     # asyncpg connection pool

worker/
  main.py         # Entry point
  listener.py     # PostgreSQL LISTEN/NOTIFY
  dispatcher.py   # HTTP delivery + attempt logging
  scheduler.py    # Retry loop

migrations/       # Numbered raw SQL files
tests/            # pytest-asyncio — 30 tests
```
