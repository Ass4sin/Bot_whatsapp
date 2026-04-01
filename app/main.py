import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import engine
from app.models.base import Base
from app.routers import health, stripe_webhook, whatsapp

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")
    yield
    await engine.dispose()
    logger.info("Database engine disposed")


app = FastAPI(
    title="Budget Bot WhatsApp",
    description="Bot WhatsApp de suivi de budget avec IA",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(whatsapp.router, prefix="/webhook", tags=["whatsapp"])
app.include_router(stripe_webhook.router, prefix="/stripe", tags=["stripe"])
app.include_router(health.router, tags=["health"])
