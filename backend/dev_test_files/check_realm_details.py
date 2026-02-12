"""
Check all potential email fields in Realm
"""

from services.keycloak_client import keycloak_client
from config import settings
import json

def check_all_realm_emails():
    print("=" * 60)
    print(f"🔍 CHECKING ALL REALM EMAILS: {settings.keycloak_realm}")
    print("=" * 60)
    print()
    
    if not keycloak_client.admin:
        print("❌ Keycloak admin not initialized")
        return

    realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
    
    # Check all fields that might be emails
    print(f"Realm: {realm.get('realm')}")
    print(f"Display Name: '{realm.get('displayName')}'")
    print(f"Display Name HTML: '{realm.get('displayNameHtml')}'")
    
    # Admin Email (used for some notifications)
    # Note: 'adminEmail' is not a standard field in RealmRepresentation?
    # It might be in 'attributes'
    
    print("\n🔍 Attributes:")
    attributes = realm.get('attributes', {})
    for k, v in attributes.items():
        if 'email' in k.lower() or 'mail' in k.lower():
             print(f"  - {k}: '{v}'")
             
    # Configured SMTP
    smtp = realm.get('smtpServer', {})
    print("\n🔍 SMTP:")
    print(json.dumps(smtp, indent=2))
    
    # Verifying if 'displayName' is used as some email part?
    # No, usually not.

if __name__ == "__main__":
    check_all_realm_emails()
