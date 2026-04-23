CREATE TABLE delivery_attempts (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id        UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    endpoint_id     UUID NOT NULL REFERENCES endpoints(id) ON DELETE CASCADE,
    attempt_number  INT NOT NULL DEFAULT 1,
    http_status     INT,                          -- NULL if request never completed
    response_body   TEXT,
    error_message   TEXT,                         -- populated on network errors
    response_ms     INT,                          -- round-trip latency
    next_retry_at   TIMESTAMPTZ,                  -- NULL when no retry scheduled
    attempted_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Worker polls for due retries — partial index keeps this fast
CREATE INDEX idx_delivery_retry ON delivery_attempts (next_retry_at)
    WHERE next_retry_at IS NOT NULL;

CREATE INDEX idx_delivery_event ON delivery_attempts (event_id);
CREATE INDEX idx_delivery_endpoint ON delivery_attempts (endpoint_id, attempted_at DESC);

COMMENT ON TABLE delivery_attempts IS 'Every HTTP delivery attempt, successful or not';
COMMENT ON COLUMN delivery_attempts.next_retry_at IS 'When to next attempt delivery; NULL means no retry pending';
