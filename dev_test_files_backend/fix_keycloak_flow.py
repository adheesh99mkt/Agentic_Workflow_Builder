import asyncio
from services.keycloak_client import keycloak_client

async def fix_otp_requirement():
    if not keycloak_client.admin: return
    
    # Get executors for 'direct grant'
    executors = keycloak_client.admin.get_authentication_flow_executions('direct grant')
    
    for ex in executors:
        if "OTP" in ex['displayName'].upper():
            print(f"Found OTP Execution: {ex['displayName']} (Requirement was: {ex['requirement']})")
            
            # Change requirement to OPTIONAL (which is 'DISABLED' or 'ALTERNATIVE' in some UI/SDKs)
            # Actually, most standard setups use 'DISABLED' for OTP in Direct Grant unless 2FA is needed.
            # We'll set it to 'DISABLED' for now to unblock you.
            
            # The SDK method is update_authentication_flow_execution_config? 
            # No, it's just update_authentication_flow_execution
            
            ex['requirement'] = 'DISABLED'
            
            try:
                keycloak_client.admin.update_authentication_flow_execution('direct grant', ex)
                print(f"✅ SUCCESSFULLY changed {ex['displayName']} to DISABLED")
            except Exception as e:
                print(f"❌ FAILED to update: {e}")

if __name__ == "__main__":
    asyncio.run(fix_otp_requirement())
