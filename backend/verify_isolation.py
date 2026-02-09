from services.email_service import email_service
import asyncio

async def test_specific_isolation():
    print("--- Testing Specific Email Isolation ---")
    
    # The user the USER invited
    target_email = "fasikig144@codgal.com"
    uid_target = email_service._find_user_id_by_email(target_email)
    print(f"Invite Target: {target_email} -> ID: {uid_target}")
    
    # The admin email that was incorrectly getting the mail
    admin_email = "adheekv99@gmail.com"
    uid_admin = email_service._find_user_id_by_email(admin_email)
    print(f"Admin Email:   {admin_email} -> ID: {uid_admin}")
    
    if uid_target == uid_admin and uid_target is not None:
        print("❌ CRITICAL BUG: Lookup is still return the same ID for different emails!")
    elif uid_target is None:
        print(f"⚠️  Note: {target_email} not found in Keycloak. You might need to invite them again.")
    else:
        print("✅ SUCCESS: Emails are correctly mapping to different IDs.")

if __name__ == "__main__":
    asyncio.run(test_specific_isolation())
