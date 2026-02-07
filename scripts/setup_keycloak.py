"""
Keycloak Setup Script
Configures Keycloak realm, clients, roles, and mappers
"""

from keycloak import KeycloakAdmin
from keycloak.exceptions import KeycloakError
import os
from dotenv import load_dotenv

load_dotenv()

# Keycloak admin credentials
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "http://localhost:8080")
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = os.getenv("KEYCLOAK_ADMIN_PASSWORD", "admin123")

# Configuration
REALM_NAME = "ai-platform"
FRONTEND_CLIENT_ID = "frontend-client"
BACKEND_CLIENT_ID = "backend-client"


def setup_keycloak():
    """Setup Keycloak configuration"""
    
    print("🔐 Setting up Keycloak...")
    
    # Connect as admin
    keycloak_admin = KeycloakAdmin(
        server_url=KEYCLOAK_URL,
        username=ADMIN_USERNAME,
        password=ADMIN_PASSWORD,
        realm_name="master",
        verify=True
    )
    
    print(f"✅ Connected to Keycloak at {KEYCLOAK_URL}")
    
    # 1. Create Realm
    print(f"\n📦 Creating realm: {REALM_NAME}")
    try:
        keycloak_admin.create_realm(
            payload={
                "realm": REALM_NAME,
                "enabled": True,
                "displayName": "AI Platform",
                "registrationAllowed": False,
                "loginWithEmailAllowed": True,
                "duplicateEmailsAllowed": False,
                "resetPasswordAllowed": True,
                "editUsernameAllowed": False
            },
            skip_exists=True
        )
        print(f"✅ Realm '{REALM_NAME}' created")
    except KeycloakError as e:
        print(f"⚠️  Realm might already exist: {e}")
    
    # Switch to new realm
    keycloak_admin.realm_name = REALM_NAME
    
    # 2. Create Frontend Client (Public)
    print(f"\n🌐 Creating frontend client: {FRONTEND_CLIENT_ID}")
    try:
        frontend_client = keycloak_admin.create_client(
            payload={
                "clientId": FRONTEND_CLIENT_ID,
                "enabled": True,
                "publicClient": True,
                "redirectUris": [
                    "http://localhost:3000/*",
                    "http://localhost:5173/*"
                ],
                "webOrigins": [
                    "http://localhost:3000",
                    "http://localhost:5173"
                ],
                "protocol": "openid-connect",
                "standardFlowEnabled": True,
                "implicitFlowEnabled": False,
                "directAccessGrantsEnabled": True,
                "attributes": {
                    "pkce.code.challenge.method": "S256"
                }
            },
            skip_exists=True
        )
        print(f"✅ Frontend client created")
    except KeycloakError as e:
        print(f"⚠️  Frontend client might already exist: {e}")
    
    # 3. Create Backend Client (Confidential)
    print(f"\n🔒 Creating backend client: {BACKEND_CLIENT_ID}")
    try:
        backend_client = keycloak_admin.create_client(
            payload={
                "clientId": BACKEND_CLIENT_ID,
                "enabled": True,
                "publicClient": False,
                "serviceAccountsEnabled": True,
                "authorizationServicesEnabled": True,
                "protocol": "openid-connect",
                "standardFlowEnabled": True,
                "directAccessGrantsEnabled": True
            },
            skip_exists=True
        )
        print(f"✅ Backend client created")
        
        # Get client secret
        client_id = keycloak_admin.get_client_id(BACKEND_CLIENT_ID)
        client_secret = keycloak_admin.get_client_secrets(client_id)
        print(f"🔑 Backend client secret: {client_secret['value']}")
        print(f"⚠️  Save this secret in your .env file as KEYCLOAK_CLIENT_SECRET")
        
    except KeycloakError as e:
        print(f"⚠️  Backend client might already exist: {e}")
    
    # 4. Create Realm Role
    print(f"\n👤 Creating realm role: platform_admin")
    try:
        keycloak_admin.create_realm_role(
            payload={
                "name": "platform_admin",
                "description": "Platform administrator"
            },
            skip_exists=True
        )
        print(f"✅ Realm role created")
    except KeycloakError as e:
        print(f"⚠️  Role might already exist: {e}")
    
    # 5. Create Client Roles
    print(f"\n🎭 Creating client roles for {BACKEND_CLIENT_ID}")
    client_id = keycloak_admin.get_client_id(BACKEND_CLIENT_ID)
    
    client_roles = [
        "tenant_admin",
        "tenant_user",
        "tenant_analyst",
        "tenant_viewer"
    ]
    
    for role_name in client_roles:
        try:
            keycloak_admin.create_client_role(
                client_role_id=client_id,
                payload={
                    "name": role_name,
                    "description": f"Tenant {role_name.split('_')[1]} role"
                },
                skip_exists=True
            )
            print(f"✅ Client role '{role_name}' created")
        except KeycloakError as e:
            print(f"⚠️  Role '{role_name}' might already exist: {e}")
    
    # 6. Create Protocol Mapper for tenant_id
    print(f"\n🗺️  Creating protocol mapper for tenant_id")
    try:
        keycloak_admin.add_mapper_to_client(
            client_id=client_id,
            payload={
                "name": "tenant-id-mapper",
                "protocol": "openid-connect",
                "protocolMapper": "oidc-usermodel-attribute-mapper",
                "consentRequired": False,
                "config": {
                    "user.attribute": "tenant_id",
                    "claim.name": "tenant_id",
                    "jsonType.label": "String",
                    "id.token.claim": "true",
                    "access.token.claim": "true",
                    "userinfo.token.claim": "true"
                }
            }
        )
        print(f"✅ Protocol mapper created")
    except KeycloakError as e:
        print(f"⚠️  Mapper might already exist: {e}")
    
    print(f"\n✅ Keycloak setup complete!")
    print(f"\n📝 Next steps:")
    print(f"1. Create tenant groups: tenant_<slug>")
    print(f"2. Set group attributes: tenant_id, tenant_status")
    print(f"3. Create users and assign to groups")
    print(f"4. Assign roles to users")


if __name__ == "__main__":
    setup_keycloak()
