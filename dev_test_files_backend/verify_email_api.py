"""
Test Email Sending via Direct HTTP Request (Bypassing Library)
"""

import httpx
import asyncio
from keycloak import KeycloakOpenID
from config import settings
import json

async def send_email_direct():
    print("=" * 60)
    print("🧪 DIRECT HELPER: Sending Email via API")
    print("=" * 60)
    print()
    
    # 1. Get Token
    print("1. Authenticating...")
    oidc = KeycloakOpenID(
        server_url=settings.keycloak_url + "/",
        client_id="admin-cli",
        realm_name="master",
        verify=True
    )
    token_info = oidc.token(settings.keycloak_admin_user, settings.keycloak_admin_password)
    token = token_info['access_token']
    print("   ✅ Authenticated")
    
    # 2. Find User
    print("2. Finding User...")
    async with httpx.AsyncClient() as client:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        user_search_url = f"{settings.keycloak_url}/admin/realms/{settings.keycloak_realm}/users"
        resp = await client.get(user_search_url, params={"email": "adheekv99@gmail.com"}, headers=headers)
        
        if resp.status_code != 200:
            print(f"   ❌ Failed to list users: {resp.status_code}")
            return
            
        users = resp.json()
        if not users:
            print("   ❌ User 'sgs.adheesh.kv@gmail.com' not found")
            print("   Trying to list ALL users:")
            
            resp_all = await client.get(user_search_url, headers=headers)
            if resp_all.status_code == 200:
                all_users = resp_all.json()
                print(f"   Found {len(all_users)} users total.")
                for u in all_users:
                    print(f"   - {u.get('username')} ({u.get('email')}, ID: {u.get('id')})")
            return
            
        user_id = users[0]['id']
        print(f"   ✅ User Found: {user_id}")
        
    # 3. Send Email
    print("3. Sending Execute Actions Email...")
    async with httpx.AsyncClient() as client:
        url = f"{settings.keycloak_url}/admin/realms/{settings.keycloak_realm}/users/{user_id}/execute-actions-email"
        
        params = {
            "client_id": settings.keycloak_frontend_client_id,
            "redirect_uri": settings.client_origin_url or "http://localhost:3000",
            "lifespan": 43200
        }
        
        # Body is array of actions
        payload = ["VERIFY_EMAIL"]
        
        print(f"   URL: {url}")
        print(f"   Params: {params}")
        
        resp = await client.put(url, params=params, json=payload, headers=headers)
        
        if resp.status_code == 204: # Success usually returns 204 No Content
            print("   ✅ SUCCESS! Email sent (204 No Content)")
        elif resp.status_code == 200:
             print("   ✅ SUCCESS! Email sent (200 OK)")
        else:
            print(f"   ❌ FAILED: {resp.status_code}")
            print(f"   Body: {resp.text}")

if __name__ == "__main__":
    asyncio.run(send_email_direct())
