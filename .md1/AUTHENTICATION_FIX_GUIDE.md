# 🔐 Complete Authentication & Email Fix Guide

## 🚨 Current Issues Identified

1. **Login not working** - PKCE flow implementation needs Keycloak client configuration
2. **Email sending after signup fails** - Missing SMTP configuration in Keycloak
3. **Invite user functionality not working** - Email service not configured

---

## ✅ SOLUTION ROADMAP

### Phase 1: Keycloak Configuration (CRITICAL)
### Phase 2: SMTP Email Setup
### Phase 3: Frontend Integration Fixes
### Phase 4: Testing & Verification

---

## 📋 PHASE 1: Keycloak Client Configuration

### Step 1.1: Configure Frontend Client (Public Client with PKCE)

1. **Access Keycloak Admin Console**
   - URL: `http://localhost:8080`
   - Username: `admin`
   - Password: `admin123`

2. **Navigate to Clients**
   - Realm: `ai-platform`
   - Click "Clients" in left sidebar

3. **Create/Update `frontend-client`**

   **General Settings:**
   - Client ID: `frontend-client`
   - Name: `Frontend Application`
   - Description: `Public client for React frontend`
   - Always display in console: `OFF`

   **Access Settings:**
   - Root URL: `http://localhost:3000`
   - Home URL: `http://localhost:3000`
   - Valid redirect URIs:
     ```
     http://localhost:3000/*
     http://localhost:5173/*
     ```
   - Valid post logout redirect URIs:
     ```
     http://localhost:3000/*
     http://localhost:5173/*
     ```
   - Web origins:
     ```
     http://localhost:3000
     http://localhost:5173
     ```

   **Capability Config:**
   - Client authentication: `OFF` (Public client)
   - Authorization: `OFF`
   - Authentication flow:
     - ✅ Standard flow (Authorization Code Flow)
     - ❌ Direct access grants (Disable for security)
     - ❌ Implicit flow
     - ❌ Service accounts roles

   **Advanced Settings:**
   - Proof Key for Code Exchange Code Challenge Method: `S256` (REQUIRED)
   - Access Token Lifespan: `5 Minutes` (300 seconds)

### Step 1.2: Configure Backend Client (Confidential Client)

1. **Create/Update `backend-client`**

   **General Settings:**
   - Client ID: `backend-client`
   - Name: `Backend API`
   - Client authentication: `ON` (Confidential)

   **Access Settings:**
   - Valid redirect URIs: `*` (backend doesn't redirect)
   - Web origins: `*`

   **Capability Config:**
   - Client authentication: `ON`
   - Authorization: `OFF`
   - Authentication flow:
     - ✅ Service accounts roles
     - ❌ Standard flow
     - ❌ Direct access grants
     - ❌ Implicit flow

   **Credentials Tab:**
   - Copy the `Client Secret` and update `.env`:
     ```
     KEYCLOAK_CLIENT_SECRET=<your-secret-here>
     ```

### Step 1.3: Configure Client Scopes & Mappers

1. **Add workspace_id to Token**
   - Go to `backend-client` → Client Scopes → Dedicated
   - Click "Add mapper" → "By configuration"
   - Select "User Attribute"
   
   **Mapper Configuration:**
   - Name: `workspace-id-mapper`
   - User Attribute: `workspace_id`
   - Token Claim Name: `workspace_id`
   - Claim JSON Type: `String`
   - Add to ID token: `ON`
   - Add to access token: `ON`
   - Add to userinfo: `ON`

---

## 📧 PHASE 2: SMTP Email Configuration

### Step 2.1: Configure Keycloak Email Settings

1. **Navigate to Realm Settings**
   - Realm: `ai-platform`
   - Click "Realm settings" → "Email" tab

2. **Email Configuration Options**

   **Option A: Gmail (For Development)**
   ```
   From: your-email@gmail.com
   From display name: AI Platform
   Reply to: noreply@yourcompany.com
   Reply to display name: AI Platform Support
   Envelope from: (leave empty)
   
   Host: smtp.gmail.com
   Port: 587
   Encryption: Enable StartTLS
   Authentication: ON
   Username: your-email@gmail.com
   Password: <app-specific-password>
   ```

   **To get Gmail App Password:**
   1. Go to Google Account → Security
   2. Enable 2-Step Verification
   3. Generate App Password for "Mail"
   4. Use that password in Keycloak

   **Option B: AWS SES (For Production)**
   ```
   From: noreply@yourdomain.com
   From display name: AI Platform
   
   Host: email-smtp.us-east-1.amazonaws.com
   Port: 587
   Encryption: Enable StartTLS
   Authentication: ON
   Username: <AWS SES SMTP Username>
   Password: <AWS SES SMTP Password>
   ```

   **Option C: SendGrid**
   ```
   From: noreply@yourdomain.com
   From display name: AI Platform
   
   Host: smtp.sendgrid.net
   Port: 587
   Encryption: Enable StartTLS
   Authentication: ON
   Username: apikey
   Password: <SendGrid API Key>
   ```

   **Option D: Mailgun**
   ```
   From: noreply@yourdomain.com
   From display name: AI Platform
   
   Host: smtp.mailgun.org
   Port: 587
   Encryption: Enable StartTLS
   Authentication: ON
   Username: postmaster@yourdomain.mailgun.org
   Password: <Mailgun SMTP Password>
   ```

3. **Test Email Configuration**
   - Click "Test connection" button
   - Enter a test email address
   - Check if email is received

### Step 2.2: Configure Email Templates (Optional)

1. **Navigate to Realm Settings → Themes**
   - Email theme: `base` (or custom theme)

2. **Customize Email Templates** (Advanced)
   - Location: `keycloak/themes/base/email/html/`
   - Templates:
     - `email-verification.ftl` - Email verification
     - `password-reset.ftl` - Password reset
     - `executeActions.ftl` - Required actions

---

## 🔧 PHASE 3: Backend Code Fixes

### Fix 3.1: Update Keycloak Client Service

The current implementation is good, but let's add better error handling:

```python
# backend/services/keycloak_client.py - Enhanced version
```

### Fix 3.2: Add Email Verification Endpoint

Create a new endpoint to manually trigger email verification:

```python
# backend/api/users.py - Add this endpoint
```

### Fix 3.3: Update Signup Flow

Ensure signup properly triggers email verification:

```python
# backend/api/onboarding.py - Already implemented correctly
```

---

## 🎨 PHASE 4: Frontend Fixes

### Fix 4.1: Update Environment Variables

Create/Update `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
VITE_KEYCLOAK_URL=http://localhost:8080
VITE_KEYCLOAK_REALM=ai-platform
VITE_KEYCLOAK_CLIENT_ID=frontend-client
```

### Fix 4.2: Verify Login Flow

The current implementation in `frontend/src/lib/auth.ts` is correct for PKCE flow.

### Fix 4.3: Add Error Handling

Already implemented in Login.tsx and Callback.tsx.

---

## 🧪 PHASE 5: Testing Checklist

### Test 1: Login Flow
- [ ] Navigate to `http://localhost:3000/login`
- [ ] Click "Sign In with Keycloak"
- [ ] Redirects to Keycloak login page
- [ ] Enter credentials
- [ ] Redirects back to `/callback`
- [ ] Successfully authenticated and redirected to dashboard

### Test 2: Signup Flow
- [ ] Navigate to `http://localhost:3000/signup`
- [ ] Fill in signup form
- [ ] Submit
- [ ] User created in Keycloak
- [ ] Verification email sent
- [ ] Click verification link in email
- [ ] Email verified
- [ ] Can now login

### Test 3: User Invitation
- [ ] Login as admin
- [ ] Navigate to user management
- [ ] Click "Invite User"
- [ ] Enter email
- [ ] Invitation email sent
- [ ] User receives email with setup link
- [ ] User clicks link and sets password
- [ ] User can login

---

## 🐛 Common Issues & Troubleshooting

### Issue 1: "Invalid redirect_uri"
**Solution:** Ensure redirect URIs in Keycloak match exactly:
- `http://localhost:3000/callback` (no trailing slash)
- Check both frontend-client and backend-client

### Issue 2: "PKCE verification failed"
**Solution:**
- Ensure `code_challenge_method` is set to `S256` in Keycloak client
- Verify PKCE is enabled in client settings

### Issue 3: "Email not sending"
**Solution:**
- Test SMTP connection in Keycloak
- Check SMTP credentials
- Verify firewall/network allows outbound SMTP
- Check Keycloak logs: `docker logs keycloak`

### Issue 4: "User not found in database after login"
**Solution:**
- User needs to complete onboarding
- Check if user exists in Keycloak but not in local DB
- Verify `/api/v1/users/me` endpoint

### Issue 5: "CORS errors"
**Solution:**
- Verify CORS settings in `backend/main.py`
- Check `allow_credentials=True`
- Ensure frontend origin is in `allow_origins`

---

## 📊 Verification Commands

### Check Keycloak Users
```bash
cd backend
python list_all_kc_users.py
```

### Check Database Users
```bash
cd backend
python check_workspaces.py
```

### Test Email Sending
```bash
cd backend
python fix_and_send_email.py user@example.com
```

### Check Backend Logs
```bash
# Terminal where backend is running
# Look for JWT verification logs
# Look for Keycloak connection logs
```

---

## 🚀 Quick Start Commands

### 1. Start Keycloak
```bash
docker-compose up -d keycloak postgres
```

### 2. Configure Keycloak (Manual - Use Admin Console)
Follow Phase 1 steps above

### 3. Start Backend
```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

### 4. Start Frontend
```bash
cd frontend
npm run dev
```

### 5. Test Login
- Open `http://localhost:3000/login`
- Click "Sign In with Keycloak"
- Should redirect and authenticate

---

## 🎯 Production Checklist

Before deploying to production:

- [ ] Change `secure=True` in cookie settings (requires HTTPS)
- [ ] Use production SMTP service (AWS SES, SendGrid, etc.)
- [ ] Enable signature verification in JWT middleware
- [ ] Set proper CORS origins (not `*`)
- [ ] Use strong encryption keys
- [ ] Enable Keycloak SSL/TLS
- [ ] Set up proper domain names
- [ ] Configure rate limiting
- [ ] Set up monitoring and alerts
- [ ] Backup Keycloak database
- [ ] Document all secrets in secure vault

---

## 📞 Support

If issues persist:
1. Check Keycloak logs: `docker logs keycloak`
2. Check backend logs in terminal
3. Check browser console for frontend errors
4. Verify all environment variables are set correctly
5. Ensure all services are running (Keycloak, Postgres, Backend, Frontend)

---

## 🔗 Useful Links

- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [OIDC Authorization Code Flow](https://openid.net/specs/openid-connect-core-1_0.html#CodeFlowAuth)
- [PKCE RFC](https://tools.ietf.org/html/rfc7636)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
