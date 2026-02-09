import asyncio
from services.keycloak_client import keycloak_client

async def check_realm_flows():
    if not keycloak_client.admin: return
    
    realm = keycloak_client.admin.get_realm('ai-platform')
    print("REALM:", realm.get('realm'))
    print("Direct Grant Flow:", realm.get('directGrantFlow'))
    print("Browser Flow:", realm.get('browserFlow'))
    print("Registration Flow:", realm.get('registrationFlow'))

if __name__ == "__main__":
    asyncio.run(check_realm_flows())
