import os

# Use test database
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["WHATSAPP_VERIFY_TOKEN"] = "test-token"
os.environ["WHATSAPP_API_TOKEN"] = "test-api-token"
os.environ["WHATSAPP_PHONE_NUMBER_ID"] = "123456789"
os.environ["ANTHROPIC_API_KEY"] = "test-key"
os.environ["OPENAI_API_KEY"] = "test-key"
os.environ["STRIPE_SECRET_KEY"] = "sk_test_xxx"
os.environ["STRIPE_WEBHOOK_SECRET"] = "whsec_test_xxx"
os.environ["STRIPE_PRICE_ID"] = "price_test_xxx"

import pytest
from httpx import ASGITransport, AsyncClient

from app.database import engine
from app.main import app
from app.models.base import Base


@pytest.fixture(autouse=True)
async def setup_database():
    """Create and drop test database for each test."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    """Create a test HTTP client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
