# 🔐 Keycloak Manual Setup Guide

Since the automated script requires additional dependencies, here's a step-by-step manual setup guide.

## Option 1: Install Dependencies and Run Script

```powershell
# From the root directory
cd scripts
pip install -r requirements.txt
python setup_keycloak.py
```

---

## Option 2: Manual Setup (Recommended for First Time)

### Step 1: Access Keycloak Admin Console

1. Open browser: **http://localhost:8080**
2. Click **Administration Console**
3. Login:
   - Username: `admin`
   - Password: `admin123`

---

### Step 2: Create Realm

1. Click dropdown at top-left (currently shows "master")
2. Click **Create Realm**
3. Settings:
   - **Realm name**: `ai-platform`
   - **Enabled**: ON
4. Click **Create**

---

### Step 3: Create Backend Client (Confidential)

1. Go to **Clients** (left menu)
2. Click **Create client**
3. **General Settings**:
   - **Client type**: OpenID Connect
   - **Client ID**: `backend-client`
   - Click **Next**
4. **Capability config**:
   - **Client authentication**: ON
   - **Authorization**: ON
   - **Standard flow**: ON
   - **Direct access grants**: ON
   - Click **Next**
5. **Login settings**:
   - Leave defaults
   - Click **Save**

6. **Get Client Secret**:
   - Go to **Credentials** tab
   - Copy the **Client secret**
   - **Save this!** You'll need it for `.env`

---

### Step 4: Create Frontend Client (Public)

1. Go to **Clients** → **Create client**
2. **General Settings**:
   - **Client type**: OpenID Connect
   - **Client ID**: `frontend-client`
   - Click **Next**
3. **Capability config**:
   - **Client authentication**: OFF (public client)
   - **Standard flow**: ON
   - **Direct access grants**: ON
   - Click **Next**
4. **Login settings**:
   - **Valid redirect URIs**: 
     - `http://localhost:3000/*`
     - `http://localhost:5173/*`
   - **Web origins**: 
     - `http://localhost:3000`
     - `http://localhost:5173`
   - Click **Save**

---

### Step 5: Create Realm Role

1. Go to **Realm roles** (left menu)
2. Click **Create role**
3. Settings:
   - **Role name**: `platform_admin`
   - **Description**: Platform administrator
4. Click **Save**

---

### Step 6: Create Client Roles

1. Go to **Clients** → **backend-client**
2. Click **Roles** tab
3. Click **Create role**
4. Create these roles one by one:
   - `workspace_admin`
   - `workspace_user`
   - `workspace_analyst`
   - `workspace_viewer`

For each role:
- **Role name**: (as above)
- **Description**: (e.g., "Workspace administrator")
- Click **Save**

---

### Step 7: Create Protocol Mapper for workspace_id

1. Go to **Clients** → **backend-client**
2. Click **Client scopes** tab
3. Click on **backend-client-dedicated**
4. Click **Add mapper** → **By configuration**
5. Select **User Attribute**
6. Settings:
   - **Name**: `workspace-id-mapper`
   - **User Attribute**: `workspace_id`
   - **Token Claim Name**: `workspace_id`
   - **Claim JSON Type**: String
   - **Add to ID token**: ON
   - **Add to access token**: ON
   - **Add to userinfo**: ON
7. Click **Save**

---

### Step 8: Create Test User (Platform Admin)

1. Go to **Users** (left menu)
2. Click **Create new user**
3. Settings:
   - **Username**: `testadmin`
   - **Email**: `testadmin@example.com`
   - **Email verified**: ON
   - **Enabled**: ON
4. Click **Create**

5. **Set Password**:
   - Go to **Credentials** tab
   - Click **Set password**
   - **Password**: `Test123!`
   - **Temporary**: OFF
   - Click **Save**
   - Confirm: **Save password**

6. **Assign Realm Role**:
   - Go to **Role mapping** tab
   - Click **Assign role**
   - Filter: **Filter by realm roles**
   - Select: `platform_admin`
   - Click **Assign**

7. **Assign Client Roles**:
   - Still in **Role mapping** tab
   - Click **Assign role**
   - Filter: **Filter by clients** → select `backend-client`
   - Select: `workspace_admin`
   - Click **Assign**

---

### Step 9: Update .env File

Copy the client secret from Step 3 and update your `.env` file:

```bash
KEYCLOAK_CLIENT_SECRET=<paste-your-client-secret-here>
```

---

### Step 10: Test Authentication

Get an access token:

```powershell
curl -X POST "http://localhost:8080/realms/ai-platform/protocol/openid-connect/token" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "client_id=backend-client" `
  -d "client_secret=<YOUR_CLIENT_SECRET>" `
  -d "username=testadmin" `
  -d "password=Test123!" `
  -d "grant_type=password"
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI...",
  "expires_in": 300,
  "refresh_expires_in": 1800,
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI...",
  "token_type": "Bearer",
  ...
}
```

**Copy the `access_token`** - you'll use this for API calls!

---

## ✅ Verification Checklist

- [ ] Realm `ai-platform` created
- [ ] Client `backend-client` created (confidential)
- [ ] Client `frontend-client` created (public)
- [ ] Client secret copied to `.env`
- [ ] Realm role `platform_admin` created
- [ ] Client roles created (workspace_admin, workspace_user, etc.)
- [ ] Protocol mapper `workspace-id-mapper` created
- [ ] User `testadmin` created
- [ ] User password set to `Test123!`
- [ ] User assigned `platform_admin` role
- [ ] Access token obtained successfully

---

## 🎯 Next Steps

Once Keycloak is configured:

1. **Start Backend**:
   ```powershell
   cd backend
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python main.py
   ```

2. **Test API**:
   - Open: http://localhost:8000/docs
   - Click **Authorize**
   - Paste your access token
   - Try creating a workspace!

---

## 🔧 Troubleshooting

### "Invalid client credentials"
→ Check `KEYCLOAK_CLIENT_SECRET` in `.env` matches Keycloak

### "User not found"
→ Verify user was created and password was set

### "Invalid grant"
→ Check username and password are correct

### "Token doesn't have workspace_id"
→ Verify protocol mapper was created correctly

---

## 📝 Important Notes

1. **Client Secret**: Keep this secure! Don't commit to git.
2. **User Passwords**: Use strong passwords in production.
3. **Token Expiry**: Default is 5 minutes. Get a new token if expired.
4. **Workspace ID**: Will be added to user attributes after workspace creation.

---

## 🚀 Ready!

Once you have your access token, you can:
- Create workspaces
- Upload schemas
- Create AI agents
- Execute queries

**Next**: Follow `TESTING_GUIDE.md` for complete API testing workflow!
