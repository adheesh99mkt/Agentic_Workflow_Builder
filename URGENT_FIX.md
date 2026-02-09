# 🚨 URGENT FIX GUIDE - Your Specific Issues

## Current Problems

1. ❌ **Login shows "Invalid credentials" even with valid credentials**
2. ✅ **SMTP is configured in Keycloak** (Good!)
3. ❌ **Email sending fails for signup**
4. ❌ **Email sending fails for user invitation**

---

## 🔥 IMMEDIATE ACTIONS

### Issue 1: Login "Invalid Credentials" Error

#### Quick Test
```bash
cd backend
python debug_login.py <your-email> <your-password>
```

This will tell you EXACTLY why login is failing.

#### Most Likely Causes:

**A. Direct Access Grants is Disabled**

If you're using the custom login form (username/password), you need:

1. Go to Keycloak Admin Console: http://localhost:8080
2. Login: admin / admin123
3. Select Realm: `ai-platform`
4. Go to: **Clients** → **frontend-client**
5. Click **Settings** tab
6. Scroll to **Capability config**
7. **Enable** "Direct access grants"
8. Click **Save**

**B. User Account Issues**

Check in Keycloak Admin Console:
- Users → Find your user
- Ensure:
  - ✅ Enabled: ON
  - ✅ Email Verified: ON (or OFF if not required)
  - ✅ Account not locked
  - ✅ Credentials tab shows password is set

**C. Wrong Username Format**

Keycloak might expect:
- Email as username (most common)
- Actual username (if different from email)

Try both in the login form.

---

### Issue 2 & 3: Email Sending Fails

#### Quick Test
```bash
cd backend
python debug_email.py <test-email@example.com>
```

This will test email sending and show detailed errors.

#### Most Likely Causes:

**A. Keycloak Can't Connect to SMTP Server**

Even though SMTP is configured, check:

1. **Test the connection in Keycloak:**
   - Realm Settings → Email tab
   - Click "Test connection"
   - Enter a test email
   - Did you receive it?

2. **If test fails, check:**
   - SMTP host is correct
   - Port is correct (587 for TLS, 465 for SSL)
   - Username is correct
   - Password is correct
   - **For Gmail: Use App Password, NOT regular password**

**B. Firewall/Network Blocking SMTP**

Check if Keycloak container can reach SMTP server:

```bash
# Test from Keycloak container
docker exec -it keycloak bash
# Then inside container:
telnet smtp.gmail.com 587
# Should connect (Ctrl+C to exit)
```

**C. Email Template Issues**

Check Keycloak logs:
```bash
docker logs keycloak | grep -i mail
docker logs keycloak | grep -i smtp
docker logs keycloak | grep -i error
```

Look for errors like:
- "Failed to send email"
- "SMTP authentication failed"
- "Connection refused"

---

## 🔧 DETAILED FIXES

### Fix 1: Enable Direct Access Grants (for custom login)

Your current login flow uses the custom form, which requires Direct Access Grants.

**Steps:**
1. Keycloak Admin Console → Clients → `frontend-client`
2. Settings tab → Capability config
3. ✅ Enable "Direct access grants"
4. Save

**Alternative:** Use redirect-based login (already implemented):
- The "Sign In with Keycloak" button uses PKCE flow
- This doesn't require Direct Access Grants
- More secure for production

### Fix 2: Gmail SMTP Configuration

If using Gmail, you MUST use an App Password:

**Steps:**
1. Go to https://myaccount.google.com/security
2. Enable 2-Step Verification (if not already)
3. Go to "App passwords"
4. Generate password for "Mail"
5. Use that password in Keycloak (NOT your regular Gmail password)

**Keycloak Email Settings:**
```
From: your-email@gmail.com
Host: smtp.gmail.com
Port: 587
Encryption: Enable StartTLS ✅
Authentication: ON ✅
Username: your-email@gmail.com
Password: <16-character App Password>
```

### Fix 3: Check Keycloak Email Methods

The current code uses:
```python
keycloak_client.admin.send_verify_email(user_id=user_id)
```

If this fails, try the alternative:
```python
keycloak_client.admin.send_update_account(
    user_id=user_id,
    payload=["VERIFY_EMAIL"]
)
```

Both are already implemented in the email service with fallback.

---

## 🧪 TESTING PROCEDURE

### Step 1: Test Login
```bash
cd backend
python debug_login.py your-email@example.com YourPassword123
```

**Expected output:**
- ✅ User found
- ✅ Login successful
- ✅ Access token received

**If it fails:**
- Read the error message
- Follow the suggested fixes
- Enable Direct Access Grants if needed

### Step 2: Test Email
```bash
cd backend
python debug_email.py your-email@example.com
```

**Expected output:**
- ✅ Keycloak connected
- ✅ User found (or created)
- ✅ Email sent
- Check your inbox

**If it fails:**
- Check SMTP configuration
- Test connection in Keycloak Admin Console
- Check Keycloak logs

### Step 3: Test Full Signup Flow
```bash
# 1. Start backend
cd backend
python -m uvicorn main:app --reload --port 8000

# 2. Start frontend (in another terminal)
cd frontend
npm run dev

# 3. Open browser
http://localhost:3000/signup

# 4. Fill form and submit
# 5. Check backend logs for errors
# 6. Check email inbox
```

---

## 📋 CHECKLIST

### Login Issue
- [ ] Run `python debug_login.py <email> <password>`
- [ ] Check if "Direct Access Grants" is enabled
- [ ] Verify user is enabled in Keycloak
- [ ] Verify password is correct
- [ ] Check browser console for errors
- [ ] Check backend logs

### Email Issue
- [ ] Run `python debug_email.py <email>`
- [ ] Test SMTP connection in Keycloak Admin Console
- [ ] Verify SMTP credentials (use App Password for Gmail)
- [ ] Check Keycloak logs: `docker logs keycloak | grep -i mail`
- [ ] Check spam folder
- [ ] Verify email template exists in Keycloak

---

## 🎯 QUICK WINS

### For Login:
**Option A:** Enable Direct Access Grants (5 minutes)
- Keycloak → Clients → frontend-client → Enable Direct Access Grants

**Option B:** Use redirect login (already working)
- Just use the "Sign In with Keycloak" button
- No configuration needed

### For Email:
**Option A:** Fix SMTP (10 minutes)
- Get Gmail App Password
- Update Keycloak Email settings
- Test connection

**Option B:** Use SendGrid (15 minutes)
- Sign up for free SendGrid account
- Get API key
- Configure in Keycloak

---

## 🆘 IF STILL STUCK

### Get Detailed Logs

```bash
# Backend logs
# (in terminal where backend is running)
# Look for errors

# Keycloak logs
docker logs keycloak --tail 100

# Keycloak logs (follow)
docker logs keycloak -f

# Filter for email errors
docker logs keycloak | grep -i "mail\|smtp\|email" | tail -20
```

### Common Error Messages

**"Invalid credentials"**
→ Enable Direct Access Grants OR use redirect login

**"unauthorized_client"**
→ Direct Access Grants is disabled

**"User not found"**
→ Create user in Keycloak first

**"Failed to send email"**
→ Check SMTP configuration

**"SMTP authentication failed"**
→ Wrong username/password (use App Password for Gmail)

**"Connection refused"**
→ Wrong host/port OR firewall blocking

---

## 📞 NEXT STEPS

1. **Run the debug scripts:**
   ```bash
   python debug_login.py <email> <password>
   python debug_email.py <email>
   ```

2. **Fix based on output:**
   - Enable Direct Access Grants if login fails
   - Fix SMTP configuration if email fails

3. **Test again:**
   - Try login
   - Try signup
   - Check email

4. **Share results:**
   - If still failing, share the output from debug scripts
   - Share Keycloak logs
   - Share backend error logs

---

**Ready to fix?** Start with the debug scripts! 🚀
