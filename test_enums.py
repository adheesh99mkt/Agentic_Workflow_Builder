import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from backend.config import settings
from backend.models.db_class import SessionType, SessionStatus

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_enum_values():
    """Test enum values"""
    try:
        # Create engine
        engine = create_async_engine(
            settings.database_url.replace("postgresql://", "postgresql+asyncpg://"),
            echo=True,
            pool_pre_ping=True
        )
        
        from sqlalchemy import text
        
        # Test enum values
        print("SessionType values:")
        print(f"  creation: {SessionType.creation}")
        print(f"  refinement: {SessionType.refinement}")
        print(f"  execution: {SessionType.execution}")
        
        print("\nSessionStatus values:")
        print(f"  active: {SessionStatus.active}")
        print(f"  completed: {SessionStatus.completed}")
        print(f"  abandoned: {SessionStatus.abandoned}")
        
        # Test a simple query with enum values
        async with engine.connect() as conn:
            # This should work if the enums are properly defined
            result = await conn.execute(text("SELECT 'creation'::session_type_enum;"))
            value = result.scalar()
            print(f"\nDatabase enum test result: {value}")
            
        await engine.dispose()
        logger.info("Enum test completed successfully")
        
    except Exception as e:
        logger.error(f"Enum test failed: {type(e).__name__}: {e}")
        logger.error("Full traceback:", exc_info=True)

if __name__ == "__main__":
    asyncio.run(test_enum_values())