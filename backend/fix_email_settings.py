"""
Fix Realm Email Settings
Forces optional fields to be null/None instead of empty strings
"""

from services.keycloak_client import keycloak_client
from config import settings
import json

def fix_realm_email_settings():
    print("=" * 60)
    print(f"🔧 FIXING REALM EMAIL SETTINGS: {settings.keycloak_realm}")
    print("=" * 60)
    print()
    
    if not keycloak_client.admin:
        print("❌ Keycloak admin not initialized")
        return

    try:
        # 1. Get current config
        realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
        smtp_server = realm.get('smtpServer', {})
        
        print("Current SMTP Config:")
        print(json.dumps(smtp_server, indent=2))
        print()
        
        # 2. Sanitize Config
        # We want to keep host, port, user, password, from, auth, ssl/starttls
        # But ensure optional fields are None if they are empty
        
        # 2. Force Valid Values onto All Fields
        # Instead of deleting/nulling, we set them to known good values
        # This eliminates ambiguity about empty strings vs nulls
        
        valid_email = "sgs.adheesh.kv@gmail.com"
        valid_name = "AI Platform"
        
        new_config = {
            "host": smtp_server.get('host', 'smtp.gmail.com'),
            "port": smtp_server.get('port', '587'),
            "from": valid_email,
            "fromDisplayName": valid_name,
            "replyTo": valid_email,
            "replyToDisplayName": valid_name,
            "envelopeFrom": valid_email,
            "user": smtp_server.get('user', valid_email),
            "password": smtp_server.get('password'), # Keep existing password
            "auth": "true",
            "ssl": "false",
            "starttls": "true"
        }
        
        print("\nNew Config to Apply:")
        print(json.dumps(new_config, indent=2))

        # 3. Update Realm
        print("\nUpdating Realm Configuration...")
        
        keycloak_client.admin.update_realm(
            settings.keycloak_realm, 
            {"smtpServer": new_config}
        )
        
        print("✅ Realm updated successfully")
        
        # 4. Verify
        updated_realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
        print("\nNew SMTP Config:")
        print(json.dumps(updated_realm.get('smtpServer'), indent=2))
        
        # 5. Test Email Sending Immediately
        print("\n🧪 Testing Email Sending (send_verify_email)...")
        # Try finding a user to test with
        users = keycloak_client.admin.get_users({"email": "sgs.adheesh.kv@gmail.com"})
        if users:
            user_id = users[0]['id']
            try:
                # Try simple verify email
                keycloak_client.admin.send_verify_email(
                    user_id=user_id,
                    client_id=settings.keycloak_frontend_client_id,
                    redirect_uri="http://localhost:3000"
                )
                print("  ✅ SUCCESS! Email sent!")
            except Exception as e:
                print(f"  ❌ Still failing: {e}")
        else:
            print("  ⚠️  Could not find user to test with")

    except Exception as e:
        print(f"❌ Error updating realm: {e}")

if __name__ == "__main__":
    fix_realm_email_settings()
