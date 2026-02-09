from services.email_service import email_service
import asyncio

async def force_invite_resend():
    target_email = "fasikig144@codgal.com"
    print(f"--- Manually Triggering Invitation Email to {target_email} ---")
    
    success = await email_service.send_invitation_email(
        user_email=target_email,
        invited_by="snowtechchennai@gmail.com"
    )
    
    if success:
        print(f"✅ SUCCESS: Invitation email sent to {target_email}")
        print("The user should click the link in their mail to set up their account.")
    else:
        print(f"❌ FAILED: Could not send email. Check logs.")

if __name__ == "__main__":
    asyncio.run(force_invite_resend())
