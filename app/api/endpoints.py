from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
import asyncpg

from app.database import get_pool
from app.models.endpoint import EndpointCreate, EndpointResponse, EndpointCreatedResponse
from app.services import endpoint_service

router = APIRouter(prefix="/endpoints", tags=["endpoints"])


async def pool_dep() -> asyncpg.Pool:
    return await get_pool()


@router.post(
    "",
    response_model=EndpointCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new webhook endpoint",
)
async def create_endpoint(
    body: EndpointCreate,
    pool: asyncpg.Pool = Depends(pool_dep),
):
    result = await endpoint_service.create_endpoint(pool, body)
    return result


@router.get(
    "",
    response_model=list[EndpointResponse],
    summary="List all active endpoints",
)
async def list_endpoints(pool: asyncpg.Pool = Depends(pool_dep)):
    return await endpoint_service.list_endpoints(pool)


@router.get(
    "/{endpoint_id}",
    response_model=EndpointResponse,
    summary="Get a single endpoint",
)
async def get_endpoint(
    endpoint_id: UUID,
    pool: asyncpg.Pool = Depends(pool_dep),
):
    endpoint = await endpoint_service.get_endpoint(pool, endpoint_id)
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return dict(endpoint)


@router.delete(
    "/{endpoint_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete (deactivate) an endpoint",
)
async def delete_endpoint(
    endpoint_id: UUID,
    pool: asyncpg.Pool = Depends(pool_dep),
):
    deleted = await endpoint_service.delete_endpoint(pool, endpoint_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Endpoint not found")
