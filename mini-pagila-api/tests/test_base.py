import pytest
from typing import AsyncGenerator, Dict
from httpx import AsyncClient
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import StaticPool

from app.main import app
from domain.database import get_session
from domain.models import SQLModel

@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
async def test_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session with SQLite."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    # Create session
    async_session = AsyncSession(engine, expire_on_commit=False)
    try:
        yield async_session
    finally:
        await async_session.close()
        
        # Drop tables
        async with engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.drop_all)

@pytest.fixture
async def client(test_db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Get test client with dependency overrides."""
    async def override_get_session():
        yield test_db_session

    app.dependency_overrides[get_session] = override_get_session
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
        
    app.dependency_overrides.clear()

@pytest.fixture
def test_film_data() -> Dict:
    """Sample film data for testing."""
    return {
        "title": "Test Film",
        "description": "A test film description",
        "release_year": 2025,
        "language_id": 1,
        "rental_duration": 3,
        "rental_rate": 4.99,
        "length": 120,
        "replacement_cost": 19.99,
        "rating": "PG",
        "special_features": ["Deleted Scenes"],
        "streaming_available": True
    }