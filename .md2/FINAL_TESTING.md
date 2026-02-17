# ✅ Email Fixed - Final Testing Guide

## 🎉 Email Configuration Working!

Great! The SMTP connection is now working. Let's test the complete authentication flow.

---

## 🧪 Complete Testing Checklist

### Test 1: Email Sending ✅ (Already Working)
- [x] SMTP configured in Keycloak
- [x] Gmail App Password set
- [x] Test connection successful

### Test 2: Verify Email Sending from Backend

```bash
cd backend
python test_email_config.py your-email@example.com
```

**Expected:**
- ✅ Keycloak connected
- ✅ User found
- ✅ Verification email sent
- ✅ Email received in inbox

---

### Test 3: Login Flow

Now let's test if login works:

```bash
cd backend
python debug_login.py your-email@example.com YourPassword123
```

**If login fails with "unauthorized_client":**

You need to enable Direct Access Grants:

1. Keycloak Admin Console: http://localhost:8080
2. Clients → `frontend-client`
3. Settings tab
4. Scroll to **Capability config**
5. ✅ Enable "Direct access grants"
6. Click Save

**Then test again.**

---

### Test 4: Full Signup Flow

```bash
# Terminal 1: Start backend
cd backend
python -m uvicorn main:app --reload --port 8000

# Terminal 2: Start frontend
cd frontend
npm run dev
```

**Test signup:**
1. Open: http://localhost:3000/signup
2. Fill in:
   - First Name: Test
   - Last Name: User
   - Email: newuser@example.com
   - Password: Test123!
   - Workspace Name: Test Workspace
   - Workspace Slug: test-workspace
3. Click "Sign Up"
4. **Check email** - You should receive verification email
5. Click verification link
6. Try to login

**Expected Backend Logs:**
```
INFO: Created/Found Keycloak user: <user-id>
INFO: Signup complete for newuser@example.com in test-workspace
INFO: Verification email sent to newuser@example.com
```

**If email NOT received:**
- Check backend logs for errors
- Check spam folder
- Run: `docker logs keycloak | grep -i mail`

---

### Test 5: User Invitation

**Create a test invitation:**

```bash
# Get access token first (login via frontend)
# Then test invite endpoint

curl -X POST http://localhost:8000/api/v1/users/invite \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "invited@example.com",
    "role": "workspace_user"
  }'
```

**Or via frontend** (if you have user management UI):
1. Login as admin
2. Go to user management
3. Click "Invite User"
4. Enter email
5. Submit

**Expected:**
- ✅ User created in Keycloak
- ✅ User created in database
- ✅ Invitation email sent
- ✅ Email received with "Set Password" link

---

### Test 6: Login via Frontend

**Option A: Redirect Login (PKCE - Recommended)**
1. Go to: http://localhost:3000/login
2. Click "Sign In with Keycloak"
3. Should redirect to Keycloak
4. Enter credentials
5. Should redirect back and login

**Option B: Custom Login Form**
1. If you have a custom login form with username/password fields
2. Enter email and password
3. Submit
4. Should login directly

**Note:** Option B requires "Direct Access Grants" enabled

---

## 🐛 Troubleshooting

### Issue: Login still shows "Invalid credentials"

**Check 1: Is Direct Access Grants enabled?**
```bash
python debug_login.py your-email@example.com YourPassword123
```

If error says "unauthorized_client":
- Enable Direct Access Grants in Keycloak
- See Test 3 above

**Check 2: Is user enabled?**
- Keycloak → Users → Find user
- Ensure "Enabled" is ON
- Ensure password is set

**Check 3: Browser console errors**
- Open DevTools → Console
- Look for CORS or network errors

---

### Issue: Email sent but not received

**Check 1: Spam folder**
- Gmail often marks Keycloak emails as spam initially

**Check 2: Email address correct**
- Verify email in Keycloak user profile
- Check for typos

**Check 3: Keycloak logs**
```bash
docker logs keycloak | grep -i "mail\|smtp" | tail -20
```

Look for:
- "Email sent successfully"
- Or error messages

---

### Issue: Signup creates user but no email

**Check backend logs:**
```
# Look for these lines:
INFO: Signup complete for <email> in <workspace>
INFO: Verification email sent to <email>
# Or
WARNING: Failed to send verification email to <email>
ERROR: Email service error: <error details>
```

**If you see "Failed to send":**
- Email service is being called but Keycloak is failing
- Check Keycloak logs
- Verify SMTP settings are saved

---

## 📊 Success Criteria

You'll know everything is working when:

- ✅ `test_email_config.py` sends email successfully
- ✅ `debug_login.py` shows "LOGIN SUCCESSFUL"
- ✅ Signup sends verification email
- ✅ Verification link works
- ✅ User can login after verification
- ✅ User invitation sends email
- ✅ Invited user can set password and login
- ✅ No errors in backend logs
- ✅ No errors in browser console

---

## 🎯 Current Status

- [x] SMTP configured ✅
- [x] Email test connection working ✅
- [ ] Login working (test with debug_login.py)
- [ ] Signup sending email (test full flow)
- [ ] User invitation sending email (test invite endpoint)

---

## 🚀 Next Steps

1. **Test login:**
   ```bash
   python debug_login.py your-email@example.com YourPassword123
   ```

2. **If login fails:** Enable Direct Access Grants

3. **Test signup flow:**
   - Start backend and frontend
   - Try signup
   - Check email

4. **Test invitation:**
   - Use invite endpoint
   - Check email

5. **Report back:**
   - What works ✅
   - What still fails ❌
   - Any error messages

---

## 📝 Quick Commands Reference

```bash
# Test email
python test_email_config.py your-email@example.com

# Test login
python debug_login.py your-email@example.com YourPassword123

# Test full system
python diagnose_system.py

# Start backend
python -m uvicorn main:app --reload --port 8000

# Check Keycloak logs
docker logs keycloak | grep -i mail

# Check all Keycloak logs
docker logs keycloak --tail 50
```

---

**Great progress! Email is working. Now let's get login working too.** 🚀

Run the debug_login.py script and let me know what it says!
