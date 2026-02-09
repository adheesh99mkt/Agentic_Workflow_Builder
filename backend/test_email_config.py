"""
Script to test email configuration using the EmailService
This script bypasses direct library calls and relies on the robust EmailService implementation.

Usage: python test_email_config.py [test_email@example.com]
"""

import sys
import asyncio
import logging
from services.email_service import email_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_email_config(test_email: str):
    print("=" * 60)
    print("🧪 TESTING EMAIL SERVICE (ROBUST)")
    print("=" * 60)
    print()
    
    print(f"1️⃣ Target User: {test_email}")
    print("   (User must already exist in Keycloak)")

    print()
    print("2️⃣ Attempting verification email...")
    
    try:
        # Call the service method directly
        success = await email_service.send_verification_email(test_email)
        
        if success:
            print(f"   ✅ SUCCESS! Email sent to {test_email}")
            print("   Please check your inbox (and spam folder).")
        else:
            print(f"   ❌ FAILED: Service returned False")
            print("   Check backend logs for detailed error.")
            
    except Exception as e:
        print(f"   ❌ EXCEPTION: {e}")
        import traceback
        traceback.print_exc()

    print()
    print("=" * 60)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_email_addr = sys.argv[1]
    else:
        print("Usage: python test_email_config.py <email>")
        sys.exit(1)
        
    asyncio.run(test_email_config(test_email_addr))
