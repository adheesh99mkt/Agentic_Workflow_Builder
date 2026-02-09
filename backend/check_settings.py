from config import settings

print(f"URL: {settings.keycloak_url}")
print(f"ADMIN_USER: {settings.keycloak_admin_user}")
print(f"ADMIN_PASS: {settings.keycloak_admin_password}")
print(f"REALM: {settings.keycloak_realm}")
print(f"BACKEND_CLIENT: {settings.keycloak_backend_client_id}")
