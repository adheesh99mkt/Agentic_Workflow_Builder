# 🎨 Theme Setup & 📧 Email Fix Guide

This guide covers two major updates:
1. **Email Sending Fix**: Implemented a robust direct API connection that bypasses library issues.
2. **Custom Login Theme**: Created a professional "AI Platform" glassmorphism theme.

---

3. **Frontend Fix**: The "Invite Member" button now correctly triggers the invitation flow (with password setup link).

---

## ✅ Part 1: Verify Email Sending

The email system has been completely rebuilt to use direct API calls (`httpx`/`requests` style) instead of the buggy library wrapper. This ensures reliable delivery.

### ✅ What's Fixed:
- **Signup Flow**: Users receive a **Verify Email** link only.
- **Invite Flow**: Invited users receive a **Set Password + Verify Email** link.
- **Frontend**: The "Invite Member" button now calls the correct API endpoint.

### How to Test
Run the following checks to confirm email sending works for your user:

1. **Open Backend Terminal**:
   ```bash
   cd backend
   ```

2. **Run Test Script**:
   Replace `adheekv99@gmail.com` with your actual Keycloak user email.
   ```bash
   python test_email_config.py adheekv99@gmail.com
   ```

   **Expected Output**:
   ```
   ✅ SUCCESS! Email sent to adheekv99@gmail.com
   Please check your inbox (and spam folder).
   ```

   If this works, the backend is ready! 🚀

---

## 🎨 Part 2: Activate Custom Login Theme

The custom theme files have been created at `keycloak/themes/ai-platform-theme`. Now you need to mount them into Keycloak.

### Step 1: Update docker-compose.yml (One-Time Setup)

1. Open `docker-compose.yml` in the root directory.
2. Find the `keycloak` service section.
3. Add the following line under `volumes`:

   ```yaml
       volumes:
         - ./keycloak/themes:/opt/keycloak/themes   <-- ADD THIS LINE
   ```

   **Example Context:**
   ```yaml
     keycloak:
       image: quay.io/keycloak/keycloak:23.0
       # ...
       ports:
         - "8080:8080"
       volumes:                                     <-- Make sure volumes section exists!
         - ./keycloak/themes:/opt/keycloak/themes   <-- MOUNT THEMES HERE
   ```

### Step 2: Restart Keycloak

Apply the changes by recreating the container:

```bash
docker-compose up -d keycloak
```
*(Wait ~30 seconds for Keycloak to start)*

### Step 3: Enable Theme in Admin Console

1. Go to **[Keycloak Admin Console](http://localhost:8080/admin)**.
2. Select your realm: **ai-platform** (top dictionary).
3. Click **Realm Settings** (left menu).
4. Click the **Themes** tab.
5. In **Login Theme** dropdown, select: `ai-platform-theme`.
6. Click **Save**.

### Step 4: Verify

Go to the account console or try logging in securely:
[http://localhost:8080/realms/ai-platform/account](http://localhost:8080/realms/ai-platform/account)

You should see the new **Glassmorphic AI Platform Login Page**! ✨

---

## 🔍 Troubleshooting

**Generic Email Error ("Please provide a valid address")**
- This is fixed in the new code by strictly validating inputs before sending to Keycloak URL.
- If you see this in logs, ensure your `Realm Settings > Email` has a valid `From` address (e.g., `sgs.adheesh.kv@gmail.com`).

**Theme Not Updating?**
- If you edit CSS and don't see changes, disable caching:
  - In `docker-compose.yml` environment variables:
    ```yaml
    KC_SPI_THEME_CACHE_THEMES: "false"
    KC_SPI_THEME_CACHE_TEMPLATES: "false"
    ```
  - Restart container.

**User Not Found?**
- Ensure the user exists in `ai-platform` realm.
- The system now performs a case-insensitive search to be more forgiving.
