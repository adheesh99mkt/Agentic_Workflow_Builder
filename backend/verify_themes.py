from services.keycloak_client import keycloak_client
from config import settings

def check_themes():
    r = keycloak_client.admin.get_realm(settings.keycloak_realm)
    print(f"Login Theme:   {r.get('loginTheme')}")
    print(f"Account Theme: {r.get('accountTheme')}")
    print(f"Email Theme:   {r.get('emailTheme')}")

if __name__ == "__main__":
    check_themes()
