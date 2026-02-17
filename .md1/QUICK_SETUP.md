# 🚀 Quick Setup Guide

## Prerequisites
- Docker and Docker Compose installed
- Python 3.9+ installed
- Node.js 16+ installed

## Step-by-Step Setup

### 1. Start Services

```bash
# Start Keycloak and PostgreSQL
docker-compose up -d keycloak postgres

# Wait for Keycloak to start (about 30 seconds)
# Check status
docker logs keycloak
```

### 2. Configure Keycloak

**Access Keycloak Admin Console:**
- URL: http://localhost:8080
- Username: `admin`
- Password: `admin123`

**Create Realm:**
1. Click dropdown at top left (currently shows "master")
2. Click "Create Realm"
3. Name: `ai-platform`
4. Click "Create"

**Configure Frontend Client:**
1. Go to Clients → Create Client
2. Client ID: `frontend-client`
3. Client Type: `OpenID Connect`
4. Click "Next"

5. **Capability config:**
   - Client authentication: `OFF`
   - Authorization: `OFF`
   - Standard flow: `ON` ✅
   - Direct access grants: `OFF`
   - Implicit flow: `OFF`
   - Service accounts: `OFF`
   - OAuth 2.0 Device Authorization Grant: `OFF`
   - OIDC CIBA Grant: `OFF`
   
6. Click "Next"

7. **Login settings:**
   - Root URL: `http://localhost:3000`
   - Home URL: `http://localhost:3000`
   - Valid redirect URIs: 
     - `http://localhost:3000/*`
     - `http://localhost:5173/*`
   - Valid post logout redirect URIs:
     - `http://localhost:3000/*`
     - `http://localhost:5173/*`
   - Web origins:
     - `http://localhost:3000`
     - `http://localhost:5173`

8. Click "Save"

9. **Advanced Settings** (scroll down):
   - Find "Proof Key for Code Exchange Code Challenge Method"
   - Set to: `S256` ✅
   - Click "Save"

**Configure Backend Client:**
1. Go to Clients → Create Client
2. Client ID: `backend-client`
3. Client Type: `OpenID Connect`
4. Click "Next"

5. **Capability config:**
   - Client authentication: `ON` ✅
   - Authorization: `OFF`
   - Standard flow: `OFF`
   - Direct access grants: `OFF`
   - Service accounts roles: `ON` ✅
   
6. Click "Save"

7. Go to "Credentials" tab
8. Copy the "Client Secret"
9. Update `.env` file:
   ```
   KEYCLOAK_CLIENT_SECRET=<paste-secret-here>
   ```

**Configure SMTP Email (CRITICAL for signup/invite):**

1. Go to Realm Settings → Email tab

2. **For Gmail (Development):**
   ```
   From: your-email@gmail.com
   From display name: AI Platform
   Host: smtp.gmail.com
   Port: 587
   Encryption: Enable StartTLS ✅
   Authentication: ON ✅
   Username: your-email@gmail.com
   Password: <app-specific-password>
   ```

   **Get Gmail App Password:**
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification
   - Go to App Passwords
   - Generate password for "Mail"
   - Use that password in Keycloak

3. **For SendGrid (Production):**
   ```
   From: noreply@yourdomain.com
   From display name: AI Platform
   Host: smtp.sendgrid.net
   Port: 587
   Encryption: Enable StartTLS ✅
   Authentication: ON ✅
   Username: apikey
   Password: <SendGrid-API-Key>
   ```

4. Click "Save"

5. **Test Email:**
   - Click "Test connection"
   - Enter your email
   - Check if you receive test email

### 3. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations (if any)
# python migrate.py

# Start backend
python -m uvicorn main:app --reload --port 8000
```

### 4. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000" > .env
echo "VITE_KEYCLOAK_URL=http://localhost:8080" >> .env
echo "VITE_KEYCLOAK_REALM=ai-platform" >> .env
echo "VITE_KEYCLOAK_CLIENT_ID=frontend-client" >> .env

# Start frontend
npm run dev
```

### 5. Test the Setup

**Test Email Configuration:**
```bash
cd backend
python test_email_config.py your-email@example.com
```

**Test Login Flow:**
1. Open browser: http://localhost:3000/login
2. Click "Sign In with Keycloak"
3. Should redirect to Keycloak login
4. Enter credentials (create user first if needed)
5. Should redirect back and authenticate

**Test Signup Flow:**
1. Open browser: http://localhost:3000/signup
2. Fill in signup form
3. Submit
4. Check email for verification link
5. Click verification link
6. Try to login

### 6. Create First User (Manual)

**Via Keycloak Admin Console:**
1. Go to Users → Add user
2. Username: `admin@example.com`
3. Email: `admin@example.com`
4. Email verified: `ON`
5. Click "Create"
6. Go to "Credentials" tab
7. Set password
8. Temporary: `OFF`
9. Click "Set Password"

**Via Signup Page:**
1. Go to http://localhost:3000/signup
2. Fill in form
3. Submit
4. Check email and verify

## Troubleshooting

### Login not working

**Check 1: Keycloak client configuration**
```bash
# Verify frontend-client settings
# - Standard flow: ON
# - PKCE: S256
# - Valid redirect URIs include callback URL
```

**Check 2: Browser console**
```
Open DevTools → Console
Look for errors during redirect
```

**Check 3: Backend logs**
```
Look for JWT verification errors
Look for "Invalid redirect_uri" errors
```

### Email not sending

**Check 1: SMTP configuration**
```bash
# In Keycloak Admin Console
# Realm Settings → Email → Test connection
```

**Check 2: Keycloak logs**
```bash
docker logs keycloak | grep -i mail
docker logs keycloak | grep -i smtp
```

**Check 3: Test script**
```bash
cd backend
python test_email_config.py your-email@example.com
```

**Check 4: Gmail specific**
- App password generated (not regular password)
- 2FA enabled on Google account
- "Less secure app access" not needed with app password

### User invitation not working

**Check 1: User creation**
```bash
cd backend
python list_all_kc_users.py
```

**Check 2: Email service**
```bash
# Check backend logs for email service errors
# Look for "Email service error" messages
```

**Check 3: Keycloak user**
```
# In Keycloak Admin Console
# Users → Find user → Check "Required Actions"
# Should have "VERIFY_EMAIL" and "UPDATE_PASSWORD"
```

## Verification Checklist

- [ ] Keycloak running on port 8080
- [ ] PostgreSQL running on port 5432
- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000/5173
- [ ] `frontend-client` configured with PKCE
- [ ] `backend-client` configured with secret
- [ ] SMTP configured and tested
- [ ] Can access Keycloak admin console
- [ ] Can access backend API docs (http://localhost:8000/docs)
- [ ] Can access frontend (http://localhost:3000)
- [ ] Login flow works end-to-end
- [ ] Signup sends verification email
- [ ] User invitation sends email

## Next Steps

Once everything is working:

1. **Create your first workspace:**
   - Signup via frontend
   - Verify email
   - Login
   - Complete onboarding

2. **Invite team members:**
   - Go to user management
   - Click "Invite User"
   - They receive email with setup link

3. **Configure your database:**
   - Add database connection
   - Import schema
   - Create agents

## Support

If you're still having issues:

1. Check all logs:
   - `docker logs keycloak`
   - `docker logs postgres`
   - Backend terminal output
   - Frontend browser console

2. Verify environment variables:
   - Backend `.env`
   - Frontend `.env`

3. Test individual components:
   - `python test_email_config.py`
   - `python check_workspaces.py`
   - `python list_all_kc_users.py`

4. Review the comprehensive guide:
   - `AUTHENTICATION_FIX_GUIDE.md`
