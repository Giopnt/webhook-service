from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db, close_db
from app.config import settings
from app.api.endpoints import router as endpoints_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="Webhook Delivery Service",
    description="Register endpoints, send events, guaranteed delivery with retries.",
    version="0.1.0",
    debug=settings.debug,
    lifespan=lifespan,
)

app.include_router(endpoints_router)


@app.get("/health", tags=["meta"])
async def health():
    return {"status": "ok"}
