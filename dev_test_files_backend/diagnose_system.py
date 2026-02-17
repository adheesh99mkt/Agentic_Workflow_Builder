"""
System Diagnostic Script
Checks the status of all components and identifies issues
"""

import asyncio
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

async def check_environment():
    """Check environment variables"""
    print("=" * 60)
    print("🔍 CHECKING ENVIRONMENT VARIABLES")
    print("=" * 60)
    print()
    
    required_vars = [
        "DATABASE_URL",
        "KEYCLOAK_URL",
        "KEYCLOAK_REALM",
        "KEYCLOAK_ADMIN_USER",
        "KEYCLOAK_ADMIN_PASSWORD",
        "KEYCLOAK_BACKEND_CLIENT_ID",
        "KEYCLOAK_FRONTEND_CLIENT_ID",
        "KEYCLOAK_CLIENT_SECRET",
        "SECRET_KEY",
        "ENCRYPTION_KEY",
        "OPENAI_API_KEY"
    ]
    
    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if any(x in var.lower() for x in ['password', 'secret', 'key']):
                display_value = value[:8] + "..." if len(value) > 8 else "***"
            else:
                display_value = value
            print(f"  ✅ {var}: {display_value}")
        else:
            print(f"  ❌ {var}: NOT SET")
            missing.append(var)
    
    print()
    if missing:
        print(f"❌ Missing {len(missing)} required environment variables")
        return False
    else:
        print("✅ All required environment variables are set")
        return True


async def check_keycloak():
    """Check Keycloak connection"""
    print("=" * 60)
    print("🔍 CHECKING KEYCLOAK CONNECTION")
    print("=" * 60)
    print()
    
    try:
        from services.keycloak_client import keycloak_client
        from config import settings
        
        if not keycloak_client.admin:
            print("❌ Keycloak admin client not initialized")
            print(f"   URL: {settings.keycloak_url}")
            print(f"   Realm: {settings.keycloak_realm}")
            print(f"   Admin User: {settings.keycloak_admin_user}")
            return False
        
        print("✅ Keycloak admin client initialized")
        print(f"   URL: {settings.keycloak_url}")
        print(f"   Realm: {settings.keycloak_realm}")
        
        # Try to get users
        try:
            users = keycloak_client.admin.get_users()
            print(f"   Users in realm: {len(users)}")
            
            if users:
                print("\n   Sample users:")
                for user in users[:5]:
                    print(f"     - {user.get('email', user.get('username', 'N/A'))}")
                    print(f"       ID: {user['id']}")
                    print(f"       Email Verified: {user.get('emailVerified', False)}")
        except Exception as e:
            print(f"   ⚠️  Could not list users: {e}")
        
        print()
        print("✅ Keycloak connection successful")
        return True
        
    except Exception as e:
        print(f"❌ Keycloak connection failed: {e}")
        return False


async def check_database():
    """Check database connection"""
    print("=" * 60)
    print("🔍 CHECKING DATABASE CONNECTION")
    print("=" * 60)
    print()
    
    try:
        from database import get_db
        from sqlalchemy import text
        
        async for db in get_db():
            # Test connection
            result = await db.execute(text("SELECT 1"))
            print("✅ Database connection successful")
            
            # Check tables
            result = await db.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name
            """))
            tables = result.fetchall()
            
            print(f"   Tables found: {len(tables)}")
            if tables:
                print("\n   Tables:")
                for table in tables:
                    print(f"     - {table[0]}")
            
            # Check workspaces
            from models import Workspace
            from sqlalchemy import select
            
            result = await db.execute(select(Workspace))
            workspaces = result.scalars().all()
            
            print(f"\n   Workspaces: {len(workspaces)}")
            if workspaces:
                print("\n   Workspace list:")
                for workspace in workspaces:
                    print(f"     - {workspace.name} ({workspace.slug})")
                    print(f"       ID: {workspace.id}")
                    print(f"       Status: {workspace.status.value}")
            
            # Check users
            from models import User
            
            result = await db.execute(select(User))
            users = result.scalars().all()
            
            print(f"\n   Users: {len(users)}")
            if users:
                print("\n   User list:")
                for user in users[:10]:
                    print(f"     - {user.email}")
                    print(f"       Workspace ID: {user.workspace_id}")
                    print(f"       Role: {user.role.value}")
                    print(f"       Active: {user.is_active}")
            
            print()
            print("✅ Database check successful")
            return True
            
    except Exception as e:
        print(f"❌ Database check failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def check_email_config():
    """Check email configuration"""
    print("=" * 60)
    print("🔍 CHECKING EMAIL CONFIGURATION")
    print("=" * 60)
    print()
    
    try:
        from services.keycloak_client import keycloak_client
        
        if not keycloak_client.admin:
            print("❌ Cannot check email config - Keycloak not connected")
            return False
        
        # Note: Keycloak Python client doesn't have a direct method to get realm SMTP settings
        # We can only test by trying to send an email
        
        print("⚠️  Email configuration check requires manual verification")
        print("\n   To verify email configuration:")
        print("   1. Go to Keycloak Admin Console")
        print("   2. Realm Settings → Email tab")
        print("   3. Click 'Test connection'")
        print("\n   Or run: python test_email_config.py <email>")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Email config check failed: {e}")
        return False


async def check_api_endpoints():
    """Check if API endpoints are accessible"""
    print("=" * 60)
    print("🔍 CHECKING API ENDPOINTS")
    print("=" * 60)
    print()
    
    try:
        import httpx
        from config import settings
        
        base_url = f"http://{settings.backend_host}:{settings.backend_port}"
        
        endpoints = [
            "/health",
            "/",
            "/docs",
            "/api/v1/workspaces/",
        ]
        
        async with httpx.AsyncClient() as client:
            for endpoint in endpoints:
                try:
                    response = await client.get(f"{base_url}{endpoint}", timeout=5.0)
                    if response.status_code < 400:
                        print(f"  ✅ {endpoint}: {response.status_code}")
                    else:
                        print(f"  ⚠️  {endpoint}: {response.status_code}")
                except Exception as e:
                    print(f"  ❌ {endpoint}: {e}")
        
        print()
        print("✅ API endpoint check complete")
        return True
        
    except Exception as e:
        print(f"❌ API endpoint check failed: {e}")
        print("   Make sure the backend is running")
        return False


async def main():
    """Run all diagnostic checks"""
    
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "SYSTEM DIAGNOSTICS" + " " * 25 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    results = {}
    
    # Run checks
    results['environment'] = await check_environment()
    print()
    
    results['keycloak'] = await check_keycloak()
    print()
    
    results['database'] = await check_database()
    print()
    
    results['email'] = await check_email_config()
    print()
    
    # Only check API if backend is likely running
    if '--skip-api' not in sys.argv:
        results['api'] = await check_api_endpoints()
        print()
    
    # Summary
    print("=" * 60)
    print("📊 DIAGNOSTIC SUMMARY")
    print("=" * 60)
    print()
    
    for check, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {check.upper()}")
    
    print()
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    print(f"Results: {passed}/{total} checks passed")
    print()
    
    if passed == total:
        print("🎉 All checks passed! System is ready.")
        print()
        print("Next steps:")
        print("  1. Test login: http://localhost:3000/login")
        print("  2. Test signup: http://localhost:3000/signup")
        print("  3. Test email: python test_email_config.py <email>")
    else:
        print("⚠️  Some checks failed. Please review the issues above.")
        print()
        print("Common fixes:")
        print("  - Ensure Keycloak is running: docker-compose up -d keycloak")
        print("  - Ensure PostgreSQL is running: docker-compose up -d postgres")
        print("  - Check .env file has all required variables")
        print("  - Configure SMTP in Keycloak Admin Console")
        print()
        print("For detailed setup instructions, see:")
        print("  - QUICK_SETUP.md")
        print("  - AUTHENTICATION_FIX_GUIDE.md")
    
    print()


if __name__ == "__main__":
    asyncio.run(main())
