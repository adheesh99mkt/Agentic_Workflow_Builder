import asyncio
from services.keycloak_client import keycloak_client

async def check_user():
    if not keycloak_client.admin: return
    user = keycloak_client.admin.get_user('28c05244-5cd8-48de-bf5f-9b0fc3dfda1b')
    print('INTERNAL_KC_ID:', user['id'])
    print('USERNAME:', user['username'])
    print('EMAIL:', user['email'])
    print('ENABLED:', user['enabled'])
    print('EMAIL_VERIFIED:', user['emailVerified'])

if __name__ == "__main__":
    asyncio.run(check_user())
