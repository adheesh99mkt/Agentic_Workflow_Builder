from services.keycloak_client import keycloak_client
from config import settings

def check_themes():
    realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
    print(f"Login Theme: {realm.get('loginTheme')}")
    print(f"Email Theme: {realm.get('emailTheme')}")
    print(f"SMTP Config Found: {'smtpServer' in realm}")

if __name__ == "__main__":
    check_themes()
