CREATE TYPE event_status AS ENUM ('pending', 'delivering', 'delivered', 'failed');

CREATE TABLE events (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type  TEXT NOT NULL,
    payload     JSONB NOT NULL,
    status      event_status NOT NULL DEFAULT 'pending',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- The worker queries pending events constantly — this index is critical
CREATE INDEX idx_events_pending ON events (created_at)
    WHERE status = 'pending';

CREATE INDEX idx_events_type ON events (event_type);

-- Trigger NOTIFY whenever a new event is inserted (wakes the worker instantly)
CREATE OR REPLACE FUNCTION notify_new_event()
RETURNS TRIGGER AS $$
BEGIN
    PERFORM pg_notify('new_event', NEW.id::text);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_notify_new_event
    AFTER INSERT ON events
    FOR EACH ROW EXECUTE FUNCTION notify_new_event();

COMMENT ON TABLE events IS 'Inbound events to be delivered to registered endpoints';
COMMENT ON COLUMN events.payload IS 'Arbitrary JSON payload from the sender';
