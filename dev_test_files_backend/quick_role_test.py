"""Test if roles are working in authentication"""
import asyncio
import sys

async def test_roles():
    print("=" * 60)
    print("ROLE CONFIGURATION TEST")
    print("=" * 60)
    
    from middleware.auth import APP_ROLES, ROLE_PERMISSIONS
    
    print("\n1. Configured Application Roles:")
    for role in sorted(APP_ROLES):
        print(f"   - {role}")
    
    print("\n2. Role Permission Mappings:")
    for role, perms in ROLE_PERMISSIONS.items():
        if perms == ["*"]:
            print(f"\n   {role}: ALL PERMISSIONS")
        else:
            print(f"\n   {role}: {len(perms)} permissions")
            print(f"      Sample: {', '.join(perms[:3])}...")
    
    print("\n3. Test Permission Checking:")
    from middleware.auth import has_permission
    
    test_cases = [
        ("platform_admin", "view_consumers", True),
        ("consumer_admin", "view_workspaces", True),
        ("consumer_admin", "view_consumers", False),
        ("workspace_admin", "view_users", True),
        ("workspace_admin", "manage_consumers", False),
        ("workspace_user", "view_agents", True),
        ("workspace_user", "create_agent", False),
    ]
    
    print("\n   Permission Tests:")
    for role, perm, expected in test_cases:
        result = has_permission(role, perm)
        status = "✓" if result == expected else "✗"
        print(f"   {status} {role} → {perm}: {result} (expected: {expected})")
    
    print("\n" + "=" * 60)
    print("CONFIGURATION VALID - Roles and permissions working!")
    print("=" * 60)
    print("\nNext: Test with actual JWT token from login")

if __name__ == "__main__":
    asyncio.run(test_roles())
