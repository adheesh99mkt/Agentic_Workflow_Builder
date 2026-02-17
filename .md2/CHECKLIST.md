# ✅ Authentication Fix Checklist

## 🚨 CRITICAL STEPS (Must Complete)

### 1. Keycloak Configuration
- [ ] Access Keycloak Admin Console (http://localhost:8080)
- [ ] Login with admin/admin123
- [ ] Ensure realm `ai-platform` exists

#### Frontend Client (`frontend-client`)
- [ ] Client Type: Public
- [ ] Standard Flow: **ENABLED**
- [ ] Direct Access Grants: **DISABLED**
- [ ] **PKCE Code Challenge Method: S256** ⚠️ CRITICAL!
- [ ] Valid Redirect URIs:
  - [ ] `http://localhost:3000/*`
  - [ ] `http://localhost:5173/*`
- [ ] Web Origins:
  - [ ] `http://localhost:3000`
  - [ ] `http://localhost:5173`

#### Backend Client (`backend-client`)
- [ ] Client Type: Confidential
- [ ] Client Authentication: **ON**
- [ ] Service Accounts: **ENABLED**
- [ ] Copy Client Secret
- [ ] Update `.env` with `KEYCLOAK_CLIENT_SECRET`

### 2. SMTP Email Configuration ⚠️ CRITICAL!
- [ ] Go to Realm Settings → Email tab
- [ ] Choose SMTP provider (Gmail/SendGrid/AWS SES/Mailgun)
- [ ] Enter SMTP settings:
  - [ ] From email
  - [ ] Host
  - [ ] Port (587 for TLS)
  - [ ] Enable StartTLS
  - [ ] Authentication ON
  - [ ] Username
  - [ ] Password/API Key
- [ ] Click "Test connection"
- [ ] Verify test email received

---

## 🧪 Testing Steps

### 3. Run Diagnostics
```bash
cd backend
python diagnose_system.py
```
- [ ] All checks pass
- [ ] Environment variables OK
- [ ] Keycloak connected
- [ ] Database connected

### 4. Test Email
```bash
cd backend
python test_email_config.py your-email@example.com
```
- [ ] Email sent successfully
- [ ] Email received in inbox (check spam)

### 5. Test Login Flow
- [ ] Start backend: `cd backend && python -m uvicorn main:app --reload`
- [ ] Start frontend: `cd frontend && npm run dev`
- [ ] Open http://localhost:3000/login
- [ ] Click "Sign In with Keycloak"
- [ ] Redirects to Keycloak login
- [ ] Enter credentials
- [ ] Redirects back to app
- [ ] Successfully authenticated

### 6. Test Signup Flow
- [ ] Open http://localhost:3000/signup
- [ ] Fill in signup form
- [ ] Submit
- [ ] Check email for verification link
- [ ] Click verification link
- [ ] Email verified
- [ ] Can login with new account

### 7. Test User Invitation
- [ ] Login as admin
- [ ] Call invite endpoint or use UI
- [ ] Invited user receives email
- [ ] User clicks link
- [ ] User sets password
- [ ] User can login

---

## 🐛 Troubleshooting

### If Login Fails
- [ ] Check browser console for errors
- [ ] Verify PKCE is S256 in Keycloak
- [ ] Verify redirect URIs match exactly
- [ ] Check backend logs for JWT errors

### If Email Fails
- [ ] Test SMTP in Keycloak Admin Console
- [ ] Check Keycloak logs: `docker logs keycloak | grep -i mail`
- [ ] Verify SMTP credentials
- [ ] Check spam folder
- [ ] For Gmail: Use App Password, not regular password

### If User Not Found
- [ ] Run `python list_all_kc_users.py`
- [ ] Run `python check_workspaces.py`
- [ ] User may need to complete onboarding
- [ ] User may exist in Keycloak but not in DB

---

## 📚 Documentation Reference

- **QUICK_SETUP.md** - Step-by-step setup guide
- **AUTHENTICATION_FIX_GUIDE.md** - Comprehensive troubleshooting
- **IMPLEMENTATION_SUMMARY.md** - What was changed and why

---

## 🎯 Success Criteria

✅ All diagnostics pass  
✅ Test email received  
✅ Login flow works  
✅ Signup sends email  
✅ Invitation sends email  
✅ No errors in logs  

---

## 🚀 Quick Commands

```bash
# Run diagnostics
cd backend && python diagnose_system.py

# Test email
cd backend && python test_email_config.py your-email@example.com

# Start backend
cd backend && python -m uvicorn main:app --reload --port 8000

# Start frontend
cd frontend && npm run dev

# Check Keycloak logs
docker logs keycloak

# Check database
cd backend && python check_workspaces.py
```

---

**Current Status:** ⬜ Not Started | 🟡 In Progress | ✅ Complete

Mark items as you complete them!
