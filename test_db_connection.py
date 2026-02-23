import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from backend.config import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_db_connection():
    """Test database connection"""
    try:
        # Create engine
        engine = create_async_engine(
            settings.database_url.replace("postgresql://", "postgresql+asyncpg://"),
            echo=True,
            pool_pre_ping=True
        )
        
        from sqlalchemy import text
        
        # Test connection
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT version();"))
            version = result.scalar()
            logger.info(f"Database connected successfully. Version: {version}")
            
            # Test a simple query
            result = await conn.execute(text("SELECT COUNT(*) FROM workspaces;"))
            count = result.scalar()
            logger.info(f"Workspaces count: {count}")
            
        await engine.dispose()
        logger.info("Database connection test completed successfully")
        
    except Exception as e:
        logger.error(f"Database connection failed: {type(e).__name__}: {e}")
        logger.error("Full traceback:", exc_info=True)

if __name__ == "__main__":
    asyncio.run(test_db_connection())