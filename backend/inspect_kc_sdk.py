from keycloak import KeycloakAdmin
import inspect

# List all methods to find the right one
print("Methods in KeycloakAdmin:")
for name in dir(KeycloakAdmin):
    if "email" in name.lower() or "verify" in name.lower() or "account" in name.lower():
        print(f" - {name}")

print("\nSignatures:")
methods = ["send_verify_email", "send_update_account", "execute_actions_email"]
for m in methods:
    try:
        sig = inspect.signature(getattr(KeycloakAdmin, m))
        print(f"{m}: {sig}")
    except Exception as e:
        print(f"{m}: NOT FOUND ({e})")
