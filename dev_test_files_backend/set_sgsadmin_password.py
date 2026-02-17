"""
Set password for SGSadmin user in Keycloak
"""
from services.keycloak_client import KeycloakManager

def set_password():
    print("=" * 80)
    print("SETTING SGSADMIN PASSWORD IN KEYCLOAK")
    print("=" * 80)

    kc = KeycloakManager()

    # Find user
    users = kc.admin.get_users({"username": "sgsadmin"})
    if not users:
        print("[ERROR] User 'sgsadmin' not found in Keycloak!")
        return

    user = users[0]
    user_id = user['id']

    print(f"\n[1/2] Found user: {user.get('username')} ({user_id})")

    # Set password
    print("\n[2/2] Setting password...")
    try:
        kc.admin.set_user_password(
            user_id=user_id,
            password="Admin#1234",
            temporary=False  # Not a temporary password
        )
        print("[OK] Password set successfully!")
        print("   - Password: Admin#1234")
        print("   - Temporary: False")

    except Exception as e:
        print(f"[ERROR] Failed to set password: {e}")
        return

    print("\n" + "=" * 80)
    print("[SUCCESS] Password configured!")
    print("=" * 80)
    print("\nYou can now login with:")
    print("  • Username: sgsadmin (or SGSadmin)")
    print("  • Password: Admin#1234")
    print("=" * 80)

if __name__ == "__main__":
    set_password()
