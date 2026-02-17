"""
Database connection and session management
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import text
from typing import AsyncGenerator
from backend.config import settings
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

# Create declarative base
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


async def set_workspace_context(session: AsyncSession, workspace_id: str):
    """
    Set the current workspace context for Row-Level Security (RLS)
    CRITICAL: Must be called before any workspace-scoped query
    """
    if workspace_id is None:
        await clear_workspace_context(session)
        return

    try:
        # Use simple string interpolation but validate/sanitize if needed
        # Postgres SET usually requires literal string in some contexts, but let's trust workspace_id from auth
        await session.execute(
            text(f"SET app.current_workspace = '{workspace_id}'")
        )
        logger.debug(f"Set workspace context: {workspace_id}")
    except Exception as e:
        logger.error(f"Failed to set workspace context: {e}")
        raise


async def clear_workspace_context(session: AsyncSession):
    """
    Clear the workspace context (optional, for cleanup)
    """
    try:
        await session.execute(
            text("RESET app.current_workspace")
        )
        logger.debug("Cleared workspace context")
    except Exception as e:
        logger.warning(f"Failed to clear workspace context: {e}")


class WorkspaceContextManager:
    """
    Context manager to temporarily clear workspace context for public queries.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.original_context = None
    
    async def __aenter__(self):
        # Try to get current context
        try:
            result = await self.session.execute(text("SHOW app.current_workspace"))
            self.original_context = result.scalar()
        except:
            self.original_context = None
        
        # Clear the context for public queries
        await clear_workspace_context(self.session)
        return self.session
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        # Restore original context if it existed
        if self.original_context and self.original_context != "none":
            try:
                await self.session.execute(
                    text(f"SET app.current_workspace = '{self.original_context}'")
                )
            except:
                pass


async def init_db():
    """
    Initialize database (create tables if not exists)
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")


async def run_migration_009():
    """Run migration 009: extend MasterPermissionMenu with code, resource, action."""
    import os
    mig_path = os.path.join(os.path.dirname(__file__), "migrations", "009_permission_model_extend.sql")
    if not os.path.exists(mig_path):
        return
    try:
        with open(mig_path, "r") as f:
            content = f.read()
        stmts = [
            s.strip() for s in content.split(";")
            if s.strip() and not s.strip().startswith("--")
        ]
        async with engine.begin() as conn:
            for stmt in stmts:
                try:
                    await conn.execute(text(stmt))
                except Exception as e:
                    err = str(e).lower()
                    if "already exists" in err or "duplicate" in err or "does not exist" in err:
                        logger.debug(f"Migration 009 skip: {e}")
                    else:
                        raise
        logger.info("Migration 009 applied")
    except Exception as e:
        logger.warning(f"Migration 009: {e}")


async def run_migration_010():
    """Run migration 010: add clone_template permission."""
    import os
    mig_path = os.path.join(os.path.dirname(__file__), "migrations", "010_add_clone_template_permission.sql")
    if not os.path.exists(mig_path):
        return
    try:
        with open(mig_path, "r") as f:
            content = f.read()
        stmts = [
            s.strip() for s in content.split(";")
            if s.strip() and not s.strip().startswith("--")
        ]
        async with engine.begin() as conn:
            for stmt in stmts:
                try:
                    await conn.execute(text(stmt))
                except Exception as e:
                    err = str(e).lower()
                    if "already exists" in err or "duplicate" in err:
                        logger.debug(f"Migration 010 skip: {e}")
                    else:
                        raise
        logger.info("Migration 010 applied")
    except Exception as e:
        logger.warning(f"Migration 010: {e}")


async def close_db():
    """
    Close database connections
    """
    await engine.dispose()
    logger.info("Database connections closed")


__all__ = [
    "get_db",
    "set_workspace_context",
    "init_db",
    "close_db",
    "run_migration_009",
    "run_migration_010",
    "engine",
    "AsyncSessionLocal",
    "Base"
]
