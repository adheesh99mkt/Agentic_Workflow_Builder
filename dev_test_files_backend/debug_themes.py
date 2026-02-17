from services.keycloak_client import keycloak_client
from config import settings

def apply_themes_sequentially():
    theme_name = "ai-platform-theme"
    categories = ["loginTheme", "emailTheme", "accountTheme"]
    
    for cat in categories:
        print(f"Setting {cat} to {theme_name}...")
        try:
            keycloak_client.admin.update_realm(settings.keycloak_realm, {cat: theme_name})
            print(f"✅ Success for {cat}")
        except Exception as e:
            print(f"❌ Failed for {cat}: {e}")

if __name__ == "__main__":
    apply_themes_sequentially()
