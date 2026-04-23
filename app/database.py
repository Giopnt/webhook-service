import asyncpg
from app.config import settings

_pool: asyncpg.Pool | None = None


async def create_pool() -> asyncpg.Pool:
    """Create the connection pool. Called once on app startup."""
    return await asyncpg.create_pool(
        dsn=settings.database_url,
        min_size=2,
        max_size=10,
        command_timeout=30,
    )


async def get_pool() -> asyncpg.Pool:
    """Return the active pool. Raises if called before startup."""
    if _pool is None:
        raise RuntimeError("Database pool is not initialised. Call create_pool() first.")
    return _pool


async def init_db() -> None:
    """Initialise the module-level pool. Called from app lifespan."""
    global _pool
    _pool = await create_pool()


async def close_db() -> None:
    """Close the pool gracefully. Called from app lifespan."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
