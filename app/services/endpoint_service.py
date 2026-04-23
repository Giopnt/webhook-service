from uuid import UUID

import asyncpg

from app.models.endpoint import EndpointCreate, generate_secret
from app.repositories import endpoint_repo


async def create_endpoint(pool: asyncpg.Pool, data: EndpointCreate) -> dict:
    secret = generate_secret()
    record = await endpoint_repo.create_endpoint(
        pool,
        url=str(data.url),
        secret=secret,
        description=data.description,
        event_types=data.event_types,
    )
    # Attach the secret so the route can return it once
    return {**dict(record), "secret": secret}


async def list_endpoints(pool: asyncpg.Pool) -> list[asyncpg.Record]:
    return await endpoint_repo.get_all_endpoints(pool)


async def get_endpoint(pool: asyncpg.Pool, endpoint_id: UUID) -> asyncpg.Record | None:
    return await endpoint_repo.get_endpoint_by_id(pool, endpoint_id)


async def delete_endpoint(pool: asyncpg.Pool, endpoint_id: UUID) -> bool:
    """Soft-delete: sets is_active = FALSE. Returns True if found and deleted."""
    result = await endpoint_repo.deactivate_endpoint(pool, endpoint_id)
    return result is not None
