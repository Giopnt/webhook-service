CREATE TABLE dead_letter_events (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id        UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    endpoint_id     UUID NOT NULL REFERENCES endpoints(id) ON DELETE CASCADE,
    total_attempts  INT NOT NULL,
    last_error      TEXT,
    payload         JSONB NOT NULL,               -- denormalised for easy replay inspection
    failed_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    replayed_at     TIMESTAMPTZ                   -- set when operator triggers a replay
);

CREATE INDEX idx_dlq_event ON dead_letter_events (event_id);
CREATE INDEX idx_dlq_endpoint ON dead_letter_events (endpoint_id);
CREATE INDEX idx_dlq_unreplayed ON dead_letter_events (failed_at)
    WHERE replayed_at IS NULL;

COMMENT ON TABLE dead_letter_events IS 'Events that exhausted all retry attempts';
COMMENT ON COLUMN dead_letter_events.replayed_at IS 'NULL = not yet replayed; set by POST /deliveries/dlq/{id}/replay';
