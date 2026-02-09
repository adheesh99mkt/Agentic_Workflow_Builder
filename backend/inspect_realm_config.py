"""
Inspect Realm Email Configuration
"""

import json
from services.keycloak_client import keycloak_client
from config import settings

def inspect_realm_config():
    print("=" * 60)
    print(f"🔍 INSPECTING REALM: {settings.keycloak_realm}")
    print("=" * 60)
    print()
    
    if not keycloak_client.admin:
        print("❌ Keycloak admin not initialized")
        return

    try:
        # Get realm representation
        realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
        
        print("✅ Realm found")
        
        # Check SMTP Server config
        smtp_server = realm.get('smtpServer', {})
        
        if not smtp_server:
            print("❌ No SMTP Server configuration found in realm!")
            return
            
        print("📧 SMTP Configuration:")
        print(f"  - from: '{smtp_server.get('from', '(missing)')}'")
        print(f"  - fromDisplayName: '{smtp_server.get('fromDisplayName', '(missing)')}'")
        print(f"  - replyTo: '{smtp_server.get('replyTo', '(missing)')}'")
        print(f"  - replyToDisplayName: '{smtp_server.get('replyToDisplayName', '(missing)')}'")
        print(f"  - envelopeFrom: '{smtp_server.get('envelopeFrom', '(missing)')}'")
        print(f"  - host: '{smtp_server.get('host', '(missing)')}'")
        print(f"  - port: '{smtp_server.get('port', '(missing)')}'")
        print(f"  - user: '{smtp_server.get('user', '(missing)')}'")
        
        print()
        
        # Validation Logic
        print("🔍 Validating Configuration:")
        
        # Check From
        from_addr = smtp_server.get('from', '')
        if not from_addr or '@' not in from_addr:
            print(f"  ❌ Invalid 'from' address: '{from_addr}'")
        else:
            print(f"  ✅ 'from' address valid: '{from_addr}'")
            
        # Check ReplyTo
        reply_to = smtp_server.get('replyTo', '')
        if reply_to and '@' not in reply_to:
             print(f"  ❌ Invalid 'replyTo' address: '{reply_to}' (Should be empty or valid email)")
        elif reply_to:
             print(f"  ✅ 'replyTo' address valid: '{reply_to}'")
        else:
             print(f"  ✅ 'replyTo' is empty (Good)")
             
        # Check EnvelopeFrom
        env_from = smtp_server.get('envelopeFrom', '')
        if env_from and '@' not in env_from:
             print(f"  ❌ Invalid 'envelopeFrom' address: '{env_from}' (Should be empty or valid email)")
        elif env_from:
             print(f"  ✅ 'envelopeFrom' address valid: '{env_from}'")
        else:
             print(f"  ✅ 'envelopeFrom' is empty (Good)")

    except Exception as e:
        print(f"❌ Error inspecting realm: {e}")

if __name__ == "__main__":
    inspect_realm_config()
