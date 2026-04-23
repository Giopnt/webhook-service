import asyncio
import os
import pytest
import asyncpg

# Point tests at the real docker postgres (or a local one)
TEST_DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://webhook:webhook@localhost:5432/webhook_service",
)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def pool():
    p = await asyncpg.create_pool(dsn=TEST_DB_URL, min_size=1, max_size=3)
    yield p
    await p.close()


@pytest.fixture(autouse=True)
async def clean_tables(pool):
    """Wipe relevant tables before each test so tests are fully isolated."""
    await pool.execute(
        "TRUNCATE endpoints, events, delivery_attempts, dead_letter_events RESTART IDENTITY CASCADE"
    )
    yield
