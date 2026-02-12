from services.email_service import email_service
import asyncio

async def test_lookup():
    print("--- Testing Email Lookup Logic ---")
    
    # 1. Test existing user
    user_email = "snowtechchennai@gmail.com"
    uid = email_service._find_user_id_by_email(user_email)
    print(f"Lookup for {user_email}: {uid}")
    
    # 2. Test non-existent user (should be None)
    fake_email = "non-existent-user-123456789@example.com"
    uid_fake = email_service._find_user_id_by_email(fake_email)
    print(f"Lookup for {fake_email}: {uid_fake}")
    
    # 3. Test admin user
    admin_email = "adheekv99@gmail.com"
    uid_admin = email_service._find_user_id_by_email(admin_email)
    print(f"Lookup for {admin_email}: {uid_admin}")

if __name__ == "__main__":
    asyncio.run(test_lookup())
