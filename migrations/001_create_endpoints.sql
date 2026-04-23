CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE endpoints (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    url         TEXT NOT NULL,
    secret      TEXT NOT NULL,                    -- used for HMAC signing
    event_types TEXT[] NOT NULL DEFAULT '{}',     -- empty = receive all types
    description TEXT,
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_endpoints_active ON endpoints (is_active)
    WHERE is_active = TRUE;

COMMENT ON TABLE endpoints IS 'Client-registered URLs that receive webhook deliveries';
COMMENT ON COLUMN endpoints.event_types IS 'Filter: empty array means receive all event types';
COMMENT ON COLUMN endpoints.secret IS 'Shared secret for HMAC-SHA256 payload signing';
