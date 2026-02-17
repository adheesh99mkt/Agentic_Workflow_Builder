from services.email_service import email_service
from services.keycloak_client import keycloak_client
from config import settings
import json

def test_lookup():
    email = "snowtechchennai@gmail.com"
    uid = email_service._find_user_id_by_email(email)
    print(f"Lookup result for {email}: {uid}")
    
    # Check current client config again
    cid = keycloak_client.admin.get_client_id(settings.keycloak_frontend_client_id)
    client = keycloak_client.admin.get_client(cid)
    print(f"Client Redirect URIs: {client.get('redirectUris')}")

if __name__ == "__main__":
    test_lookup()
