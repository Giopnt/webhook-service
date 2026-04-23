import pytest
from httpx import AsyncClient, ASGITransport
import asyncpg

from app.main import app
from app.database import _pool as get_current_pool
import app.database as db_module


@pytest.fixture
async def client(pool):
    """HTTP test client wired to the real test DB pool."""
    db_module._pool = pool
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


class TestCreateEndpoint:
    async def test_returns_201_with_secret(self, client):
        resp = await client.post("/endpoints", json={"url": "https://example.com/hook"})
        assert resp.status_code == 201
        data = resp.json()
        assert "id" in data
        assert "secret" in data
        assert len(data["secret"]) == 64  # 32 bytes hex
        assert data["url"] == "https://example.com/hook"
        assert data["is_active"] is True

    async def test_event_types_stored_lowercase(self, client):
        resp = await client.post(
            "/endpoints",
            json={"url": "https://example.com/hook", "event_types": ["Order.Created", "USER.DELETED"]},
        )
        assert resp.status_code == 201
        assert resp.json()["event_types"] == ["order.created", "user.deleted"]

    async def test_rejects_invalid_url(self, client):
        resp = await client.post("/endpoints", json={"url": "not-a-url"})
        assert resp.status_code == 422

    async def test_rejects_missing_url(self, client):
        resp = await client.post("/endpoints", json={})
        assert resp.status_code == 422


class TestListEndpoints:
    async def test_returns_empty_list_initially(self, client):
        resp = await client.get("/endpoints")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_returns_created_endpoints(self, client):
        await client.post("/endpoints", json={"url": "https://a.com/hook"})
        await client.post("/endpoints", json={"url": "https://b.com/hook"})
        resp = await client.get("/endpoints")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    async def test_secret_not_in_list_response(self, client):
        await client.post("/endpoints", json={"url": "https://example.com/hook"})
        resp = await client.get("/endpoints")
        for endpoint in resp.json():
            assert "secret" not in endpoint


class TestGetEndpoint:
    async def test_returns_endpoint_by_id(self, client):
        created = (await client.post("/endpoints", json={"url": "https://example.com/hook"})).json()
        resp = await client.get(f"/endpoints/{created['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == created["id"]

    async def test_returns_404_for_unknown_id(self, client):
        resp = await client.get("/endpoints/00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404


class TestDeleteEndpoint:
    async def test_soft_deletes_endpoint(self, client):
        created = (await client.post("/endpoints", json={"url": "https://example.com/hook"})).json()
        resp = await client.delete(f"/endpoints/{created['id']}")
        assert resp.status_code == 204

        # Should no longer appear in list
        listed = (await client.get("/endpoints")).json()
        assert all(e["id"] != created["id"] for e in listed)

    async def test_returns_404_deleting_unknown(self, client):
        resp = await client.delete("/endpoints/00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404

    async def test_returns_404_deleting_already_deleted(self, client):
        created = (await client.post("/endpoints", json={"url": "https://example.com/hook"})).json()
        await client.delete(f"/endpoints/{created['id']}")
        resp = await client.delete(f"/endpoints/{created['id']}")
        assert resp.status_code == 404
