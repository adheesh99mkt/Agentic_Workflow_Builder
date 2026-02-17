import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import Builder, BuilderType
from config import settings
import json

async def inspect_builders_table():
    """Inspect what's actually stored in the builders table"""
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            print("=" * 80)
            print("🔍 BUILDERS TABLE INSPECTION")
            print("=" * 80)
            
            # Get all builders
            builders_result = await session.execute(select(Builder))
            builders = builders_result.scalars().all()
            
            print(f"\n📊 Found {len(builders)} builder definitions:")
            print("-" * 50)
            
            for builder in builders:
                print(f"\n🏗️  Builder: {builder.name}")
                print(f"   Type: {builder.type.value}")
                print(f"   Version: {builder.version}")
                print(f"   Status: {builder.status}")
                print(f"   Description: {builder.description}")
                print(f"   Capabilities: {builder.capabilities}")
                if builder.config_json:
                    print(f"   Config: {json.dumps(builder.config_json, indent=2)}")
                else:
                    print(f"   Config: {{}} (empty)")
            
            # Show the relationship to actual code files
            print(f"\n" + "=" * 80)
            print("📁 ACTUAL BUILDER IMPLEMENTATIONS (NOT in database):")
            print("=" * 80)
            print("The actual builder logic is implemented in separate files:")
            print("  • backend/agents/report_builder.py")
            print("  • backend/agents/analysis_builder.py") 
            print("  • backend/agents/domain_expert_builder.py")
            print("")
            print("The database only stores metadata/configurations that:")
            print("  • Define what builders are available")
            print("  • Control builder versions")
            print("  • Store workspace-specific configurations")
            print("  • Enable/disable builders per workspace")
            
            await engine.dispose()
            
        except Exception as e:
            print(f'❌ Failed to inspect builders table: {e}')
            raise

if __name__ == '__main__':
    asyncio.run(inspect_builders_table())