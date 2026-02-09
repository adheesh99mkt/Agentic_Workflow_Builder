"""
Interactive PKCE Flow Test
Use this to debug "Backend token exchange backend" errors.
"""
import asyncio
import hashlib
import base64
import os
import httpx
import secrets
from config import settings

def generate_pkce():
    # 1. Generate Verifier
    # Match frontend: 32 bytes of entropy -> hex string? 
    # Frontend: Array.from(Uint32Array(32), ...).join('') -> 64 hex chars
    # We'll use 32 random bytes -> hex = 64 chars.
    verifier = secrets.token_hex(32)
    
    # 2. Generate Challenge
    # SHA-256 hash of verifier (ASCII bytes)
    verifier_bytes = verifier.encode('ascii')
    digest = hashlib.sha256(verifier_bytes).digest()
    
    # Base64URL encode without padding
    challenge = base64.urlsafe_b64encode(digest).decode('ascii').rstrip('=')
    
    return verifier, challenge

async def run_flow():
    print("="*60)
    print("🔐 TEST PKCE AUTH FLOW")
    print("="*60)
    
    # 1. Generate PKCE
    verifier, challenge = generate_pkce()
    print(f"1. Generated PKCE Verifier: {verifier[:10]}...")
    print(f"2. Generated PKCE Challenge: {challenge}")
    
    # 3. Construct Login URL
    redirect_uri = "http://localhost:3000/callback"
    realm = settings.keycloak_realm
    client_id = settings.keycloak_frontend_client_id
    
    auth_url = (
        f"{settings.keycloak_url}/realms/{realm}/protocol/openid-connect/auth"
        f"?client_id={client_id}"
        f"&response_type=code"
        f"&scope=openid"
        f"&redirect_uri={redirect_uri}"
        f"&code_challenge={challenge}"
        f"&code_challenge_method=S256"
    )
    
    print("\n👉 ACTION REQUIRED: Open this URL in your browser:")
    print("-" * 20)
    print(auth_url)
    print("-" * 20)
    
    print("\n👉 After logging in, you will be redirected to localhost:3000/callback.")
    print("   Look at the URL bar and copy the 'code' parameter.")
    print("   Example: http://localhost:3000/callback?session_state=...&code=YOUR_CODE_HERE")
    
    code = input("\n📝 Paste the CODE here: ").strip()
    
    if not code:
        print("❌ No code provided.")
        return

    # 4. Exchange Token
    print("\n🔄 Exchanging Code for Token...")
    token_url = f"{settings.keycloak_url}/realms/{realm}/protocol/openid-connect/token"
    
    data = {
        "grant_type": "authorization_code",
        "client_id": client_id,
        "code": code,
        "redirect_uri": redirect_uri,
        "code_verifier": verifier
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                token_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            if response.status_code == 200:
                tokens = response.json()
                print("\n✅ SUCCESS! Token Exchange Worked.")
                print(f"   Access Token: {tokens.get('access_token')[:20]}...")
            else:
                print(f"\n❌ FAILED: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"\n❌ EXCEPTION: {e}")

if __name__ == "__main__":
    asyncio.run(run_flow())
