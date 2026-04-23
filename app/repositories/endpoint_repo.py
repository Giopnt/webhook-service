from uuid import UUID

import asyncpg


async def create_endpoint(
    pool: asyncpg.Pool,
    *,
    url: str,
    secret: str,
    description: str | None,
    event_types: list[str],
) -> asyncpg.Record:
    return await pool.fetchrow(
        """
        INSERT INTO endpoints (url, secret, description, event_types)
        VALUES ($1, $2, $3, $4)
        RETURNING id, url, description, event_types, is_active, created_at, updated_at
        """,
        url,
        secret,
        description,
        event_types,
    )


async def get_all_endpoints(pool: asyncpg.Pool) -> list[asyncpg.Record]:
    return await pool.fetch(
        """
        SELECT id, url, description, event_types, is_active, created_at, updated_at
        FROM endpoints
        WHERE is_active = TRUE
        ORDER BY created_at DESC
        """
    )


async def get_endpoint_by_id(
    pool: asyncpg.Pool, endpoint_id: UUID
) -> asyncpg.Record | None:
    return await pool.fetchrow(
        """
        SELECT id, url, secret, description, event_types, is_active, created_at, updated_at
        FROM endpoints
        WHERE id = $1
        """,
        endpoint_id,
    )


async def deactivate_endpoint(
    pool: asyncpg.Pool, endpoint_id: UUID
) -> asyncpg.Record | None:
    return await pool.fetchrow(
        """
        UPDATE endpoints
        SET is_active = FALSE, updated_at = NOW()
        WHERE id = $1 AND is_active = TRUE
        RETURNING id
        """,
        endpoint_id,
    )


async def get_active_endpoints_for_event_type(
    pool: asyncpg.Pool, event_type: str
) -> list[asyncpg.Record]:
    """Returns endpoints that should receive this event type.
    An endpoint with an empty event_types array receives everything.
    """
    return await pool.fetch(
        """
        SELECT id, url, secret, event_types
        FROM endpoints
        WHERE is_active = TRUE
          AND (
            array_length(event_types, 1) IS NULL
            OR $1 = ANY(event_types)
          )
        """,
        event_type,
    )
