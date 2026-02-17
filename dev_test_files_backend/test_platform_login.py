"""
Test platform_admin login flow
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from models import User
from config import settings
import uuid

async def test_login():
    print("=" * 80)
    print("TESTING PLATFORM_ADMIN LOGIN FLOW")
    print("=" * 80)

    db_url = settings.database_url.replace('postgresql://', 'postgresql+asyncpg://')
    engine = create_async_engine(db_url, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Simulate what happens when user logs in
        keycloak_id = uuid.UUID("23a961ee-15a0-47c2-8af6-7aa94a8febdc")

        print(f"\n[1/3] Looking up user by keycloak_id: {keycloak_id}")

        from sqlalchemy.orm import joinedload
        from models import WorkspaceRole

        result = await session.execute(
            select(User)
            .options(
                joinedload(User.workspace_role).joinedload(WorkspaceRole.master_role)
            )
            .where(User.keycloak_id == keycloak_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            print("[ERROR] User not found!")
            return

        print("[OK] User found!")
        print(f"   - Email: {user.email}")
        print(f"   - Workspace ID: {user.workspace_id}")
        print(f"   - Role: {user.role}")

        print("\n[2/3] Building UserResponse (simulating API response)")

        # This is what the /users/me endpoint does
        try:
            workspace_role_info = None
            if user.workspace_role and user.workspace_role.master_role:
                workspace_role_info = {
                    'id': str(user.workspace_role.id),
                    'master_role_id': str(user.workspace_role.master_role_id),
                    'master_role_name': user.workspace_role.master_role.name,
                    'is_system_role': user.workspace_role.is_system_role,
                }
                print(f"   - Workspace Role: {workspace_role_info['master_role_name']}")

            # Simulate UserResponse creation
            response_data = {
                'id': str(user.id),
                'workspace_id': str(user.workspace_id) if user.workspace_id else None,  # This is the fix!
                'email': user.email,
                'role': user.role.value,
                'workspace_role': workspace_role_info,
                'is_active': user.is_active,
                'email_verified': False,
                'created_at': user.created_at.isoformat(),
                'menu_items': []
            }

            print("[OK] UserResponse created successfully!")
            print(f"   Response data: {response_data}")

        except Exception as e:
            print(f"[ERROR] Failed to create UserResponse: {e}")
            import traceback
            traceback.print_exc()
            return

        print("\n[3/3] Testing Keycloak connection")
        try:
            from services.keycloak_client import KeycloakManager
            kc = KeycloakManager()

            # Try to get the user from Keycloak
            kc_user = kc.admin.get_user(str(keycloak_id))
            print(f"[OK] Found in Keycloak!")
            print(f"   - Username: {kc_user.get('username')}")
            print(f"   - Email: {kc_user.get('email')}")
            print(f"   - Enabled: {kc_user.get('enabled')}")

        except Exception as e:
            print(f"[WARN] Keycloak check failed: {e}")

        print("\n" + "=" * 80)
        print("[SUCCESS] Platform admin login flow test completed!")
        print("=" * 80)
        print("\nNext steps:")
        print("1. Restart backend server: uvicorn main:app --reload")
        print("2. Try logging in at: http://localhost:5173/login")
        print("3. Username: SGSadmin")
        print("4. Password: Admin#1234")
        print("=" * 80)

if __name__ == "__main__":
    asyncio.run(test_login())
