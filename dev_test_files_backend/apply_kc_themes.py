from services.keycloak_client import keycloak_client
from config import settings

def apply_all_themes():
    theme_name = "ai-platform-theme"
    print(f"--- Applying Theme: {theme_name} to ALL categories ---")
    
    # We now have folders for login, account, and email. admin can just use base or login.
    payload = {
        "loginTheme": theme_name,
        "accountTheme": theme_name,
        "emailTheme": theme_name,
        "adminConsoleTheme": "keycloak" # Keep admin console standard to avoid visibility issues
    }
    
    try:
        keycloak_client.admin.update_realm(settings.keycloak_realm, payload)
        print("✅ Successfully updated Login, Account, and Email themes.")
    except Exception as e:
        print(f"❌ Error applying themes: {e}")

if __name__ == "__main__":
    apply_all_themes()
