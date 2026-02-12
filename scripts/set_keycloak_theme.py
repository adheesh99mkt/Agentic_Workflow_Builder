"""
Script to Programmatically Select Keycloak Login Theme
"""
import logging
import json
from services.keycloak_client import keycloak_client
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def set_theme():
    print("="*60)
    print(f"🎨 SETTING LOGIN THEME FOR REALM: {settings.keycloak_realm}")
    print("="*60)

    try:
        if not keycloak_client.admin:
            print("❌ Admin client not initialized")
            return

        conn = keycloak_client.admin.connection
        
        # Payload to update realm
        payload = {
            "loginTheme": "ai-platform-theme"
        }
        
        url = f"{settings.keycloak_url}/admin/realms/{settings.keycloak_realm}"
        response = conn.raw_put(url, data=json.dumps(payload))
        
        if response.status_code == 204:
            print(f"✅ SUCCESS! Login theme set to 'ai-platform-theme' for realm '{settings.keycloak_realm}'.")
            print("   Please refresh your login page.")
        else:
            print(f"❌ Failed to set theme: {response.status_code}")
            print(f"   Response: {response.text}")

    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    set_theme()
