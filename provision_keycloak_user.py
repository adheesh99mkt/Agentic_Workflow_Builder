#!/usr/bin/env python3
"""
Provision Keycloak user in application database
Creates the necessary database records for a Keycloak user to work with your application
"""
import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select, text
from sqlalchemy.orm import sessionmaker

# Import your models (adjust path as needed)
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from models.db_class import User, Workspace, WorkspaceRole, MasterRole
    from config.settings import settings
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're running this from the project root directory")
    sys.exit(1)

async def provision_user_in_database():
    """Create database records for the Keycloak test user"""
    
    # Database connection
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            print("🔍 Checking database setup...")
            
            # 1. Check if Platform workspace exists
            workspace_result = await session.execute(
                select(Workspace).where(Workspace.name == 'Platform')
            )
            workspace = workspace_result.scalars().first()
            
            if not workspace:
                print("❌ Platform workspace not found!")
                print("Creating Platform workspace...")
                
                workspace = Workspace(
                    id=uuid.uuid4(),
                    name='Platform',
                    slug='platform',
                    description='Platform workspace',
                    status='active'
                )
                session.add(workspace)
                await session.commit()
                await session.refresh(workspace)
                print("✅ Created Platform workspace")
            
            # 2. Check if workspace_user master role exists
            role_result = await session.execute(
                select(MasterRole).where(MasterRole.name == 'workspace_user')
            )
            master_role = role_result.scalars().first()
            
            if not master_role:
                print("❌ workspace_user master role not found!")
                print("Creating workspace_user master role...")
                
                master_role = MasterRole(
                    id=uuid.uuid4(),
                    name='workspace_user',
                    display_name='Workspace User',
                    description='Regular workspace user role'
                )
                session.add(master_role)
                await session.commit()
                await session.refresh(master_role)
                print("✅ Created workspace_user master role")
            
            # 3. Check if workspace role exists for this workspace
            ws_role_result = await session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.workspace_id == workspace.id)
                .where(WorkspaceRole.master_role_id == master_role.id)
            )
            workspace_role = ws_role_result.scalars().first()
            
            if not workspace_role:
                print("❌ Workspace role not found!")
                print("Creating workspace role...")
                
                workspace_role = WorkspaceRole(
                    id=uuid.uuid4(),
                    workspace_id=workspace.id,
                    master_role_id=master_role.id,
                    is_system_role=True
                )
                session.add(workspace_role)
                await session.commit()
                await session.refresh(workspace_role)
                print("✅ Created workspace role")
            
            # 4. Check if user already exists
            # First, we need to get the Keycloak user ID
            # For the test user we created, the Keycloak ID was: 75449af8-df1d-448d-ae94-6f4e5cd97b6d
            keycloak_user_id = uuid.UUID('75449af8-df1d-448d-ae94-6f4e5cd97b6d')
            
            user_result = await session.execute(
                select(User).where(User.keycloak_id == keycloak_user_id)
            )
            existing_user = user_result.scalars().first()
            
            if existing_user:
                print(f"✅ User already exists in database: {existing_user.email}")
                print(f"   User ID: {existing_user.id}")
                print(f"   Workspace: {existing_user.workspace_id}")
                return
            
            # 5. Create the user record
            print("Creating user record in database...")
            
            user = User(
                id=uuid.uuid4(),
                keycloak_id=keycloak_user_id,
                email='testuser@example.com',
                name='Test User',
                workspace_id=workspace.id,
                workspace_role_id=workspace_role.id,
                is_active=True
            )
            
            session.add(user)
            await session.commit()
            await session.refresh(user)
            
            print("✅ User provisioned successfully!")
            print(f"   Database User ID: {user.id}")
            print(f"   Keycloak ID: {user.keycloak_id}")
            print(f"   Email: {user.email}")
            print(f"   Workspace: {workspace.name}")
            print(f"   Role: {master_role.display_name}")
            
            # 6. Verify the setup
            print("\n🔍 Verifying setup...")
            verify_result = await session.execute(
                select(User)
                .join(WorkspaceRole)
                .join(MasterRole)
                .where(User.keycloak_id == keycloak_user_id)
            )
            verified_user = verify_result.scalars().first()
            
            if verified_user:
                print("✅ Verification successful!")
                print(f"   User can access workspace: {verified_user.workspace.name}")
                print(f"   User has role: {verified_user.workspace_role.master_role.display_name}")
            else:
                print("❌ Verification failed!")
                
        except Exception as e:
            await session.rollback()
            print(f"❌ Error provisioning user: {e}")
            raise
        finally:
            await engine.dispose()

async def check_database_connection():
    """Test database connection"""
    try:
        engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print("✅ Database connection successful")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Provisioning Keycloak User in Database")
    print("=" * 50)
    
    # Test database connection first
    if not asyncio.run(check_database_connection()):
        print("Cannot proceed without database connection")
        sys.exit(1)
    
    # Provision the user
    asyncio.run(provision_user_in_database())
    
    print("\n" + "=" * 50)
    print("📋 NEXT STEPS:")
    print("1. Try logging in again at: http://localhost:3000/login")
    print("2. Use credentials:")
    print("   Username: testuser")
    print("   Password: Test1234!")
    print("3. The /users/me endpoint should now work correctly")