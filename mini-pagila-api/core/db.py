from typing import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlmodel import SQLModel

from core.config import settings

# Create async engine with connection pooling
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.ENVIRONMENT == "development",
    future=True,
    pool_pre_ping=True,  # Enable connection health checks
    pool_size=10,  # Maximum number of connections in the pool
    max_overflow=20  # Maximum number of connections that can be created beyond pool_size
)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False  # Prevent implicit flushing
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides an async database session.
    
    Yields:
        AsyncSession: Database session that's automatically closed after request
    
    Usage:
        @app.get("/items")
        async def get_items(session: AsyncSession = Depends(get_session)):
            # Use session here
    """
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()

# Dependency to get session with manual cleanup
async def get_transactional_session() -> AsyncSession:
    """
    Get a session for explicit transaction management.
    Must be used with async context manager.
    
    Usage:
        async with get_transactional_session() as session:
            async with session.begin():
                # Perform transactional operations
    """
    session = async_session_maker()
    try:
        return session
    except Exception:
        await session.close()
        raise

# Initialize models
async def init_db() -> None:
    """Initialize database schema."""
    async with engine.begin() as conn:
        # Import all models here to ensure they're registered with SQLModel
        from domain.models import Film, Customer, Rental, StreamingSubscription  # noqa
        await conn.run_sync(SQLModel.metadata.create_all)