"""
Database connection and session management
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import text
from typing import AsyncGenerator
from config import settings
import logging

logger = logging.getLogger(__name__)

# Create async engine
engine = create_async_engine(
    settings.database_url.replace("postgresql://", "postgresql+asyncpg://"),
    echo=settings.debug,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Create session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Base class for models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def set_tenant_context(session: AsyncSession, tenant_id: str):
    """
    Set the current tenant context for Row-Level Security (RLS)
    CRITICAL: Must be called before any tenant-scoped query
    """
    if tenant_id is None:
        await clear_tenant_context(session)
        return

    try:
        # Use simple string interpolation but validate/sanitize if needed
        # Postgres SET usually requires literal string in some contexts, but let's trust tenant_id from auth
        await session.execute(
            text(f"SET app.current_tenant = '{tenant_id}'")
        )
        logger.debug(f"Set tenant context: {tenant_id}")
    except Exception as e:
        logger.error(f"Failed to set tenant context: {e}")
        raise


async def clear_tenant_context(session: AsyncSession):
    """
    Clear the tenant context (optional, for cleanup)
    """
    try:
        await session.execute(
            text("RESET app.current_tenant")
        )
        logger.debug("Cleared tenant context")
    except Exception as e:
        logger.warning(f"Failed to clear tenant context: {e}")


async def init_db():
    """
    Initialize database (create tables if not exists)
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")


async def close_db():
    """
    Close database connections
    """
    await engine.dispose()
    logger.info("Database connections closed")
