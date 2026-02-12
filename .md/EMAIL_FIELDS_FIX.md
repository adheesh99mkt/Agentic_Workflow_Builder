# 🔍 Email Configuration Troubleshooting

## Current Status

✅ **User email is valid:** `sgs.adheesh.kv@gmail.com`  
✅ **From field is set:** `sgs.adheesh.kv@gmail.com`  
❌ **Email still failing:** "Please provide a valid address"

---

## 🎯 The Problem

Keycloak's "Please provide a valid address" error can be caused by **ANY** of these email fields being invalid:

1. ❌ **From** field
2. ❌ **Reply To** field  
3. ❌ **Envelope From** field
4. ❌ **From Display Name** (if it contains special characters)

---

## ✅ SOLUTION: Check ALL Email Fields

### Go to Keycloak Email Settings

1. **Keycloak Admin Console:** http://localhost:8080
2. **Realm:** `ai-platform` (NOT master!)
3. **Realm Settings** → **Email** tab

### Set These Fields EXACTLY:

```
From: sgs.adheesh.kv@gmail.com
From display name: AI Platform
Reply to: (LEAVE EMPTY or use same email)
Reply to display name: (LEAVE EMPTY)
Envelope from: (LEAVE EMPTY)

Host: smtp.gmail.com
Port: 587
Encryption: ✅ Enable StartTLS
Authentication: ✅ ON
Username: sgs.adheesh.kv@gmail.com
Password: <your-gmail-app-password>
```

### ⚠️ CRITICAL: Empty Fields

**If you have anything in these fields, CLEAR THEM:**
- Reply to: **DELETE any text, leave EMPTY**
- Reply to display name: **DELETE any text, leave EMPTY**  
- Envelope from: **DELETE any text, leave EMPTY**

**Why?** If these fields contain invalid email addresses (like just a name without @domain), Keycloak will fail with "Please provide a valid address".

---

## 🧪 After Fixing

### Step 1: Test in Keycloak
1. Click **Save**
2. Click **Test connection**
3. Enter: `sgs.adheesh.kv@gmail.com`
4. Click **Submit**
5. **Check your email** - Should receive test email

### Step 2: Test from Backend
```bash
cd backend
python test_email_config.py sgs.adheesh.kv@gmail.com
```

**Expected:**
```
✅ Keycloak Admin connected
✅ User found
✅ Verification email sent successfully!
```

---

## 🔍 Common Issues

### Issue 1: "Reply To" field has invalid value

❌ **Wrong:**
```
Reply to: Support
Reply to: AI Platform Support
Reply to: noreply
```

✅ **Correct:**
```
Reply to: (empty)
OR
Reply to: sgs.adheesh.kv@gmail.com
```

### Issue 2: "From Display Name" has special characters

❌ **Wrong:**
```
From display name: AI Platform <support>
From display name: "AI Platform"
```

✅ **Correct:**
```
From display name: AI Platform
From display name: (empty)
```

### Issue 3: "Envelope From" is set

❌ **Wrong:**
```
Envelope from: anything
```

✅ **Correct:**
```
Envelope from: (empty)
```

---

## 📸 Screenshot Checklist

Your Keycloak Email tab should look like this:

```
┌─────────────────────────────────────────┐
│ From: sgs.adheesh.kv@gmail.com         │
│ From display name: AI Platform          │
│ Reply to: [                    ]        │ ← EMPTY!
│ Reply to display name: [       ]        │ ← EMPTY!
│ Envelope from: [               ]        │ ← EMPTY!
│                                         │
│ Host: smtp.gmail.com                    │
│ Port: 587                               │
│ ☑ Enable StartTLS                      │
│ ☑ Enable Authentication                │
│ Username: sgs.adheesh.kv@gmail.com     │
│ Password: ****************             │
│                                         │
│ [Save] [Test connection]                │
└─────────────────────────────────────────┘
```

---

## 🚨 If Still Failing

### Check Keycloak Logs for Exact Field

```bash
docker logs ai-platform-keycloak --tail 200 | findstr /I "address email"
```

Look for which field is causing the issue:
- "From address invalid"
- "Reply-to address invalid"  
- "Envelope address invalid"

---

## 💡 Quick Fix

**The fastest way:**

1. **Clear ALL optional fields:**
   - Reply to: **CLEAR**
   - Reply to display name: **CLEAR**
   - Envelope from: **CLEAR**

2. **Keep only required fields:**
   - From: `sgs.adheesh.kv@gmail.com`
   - From display name: `AI Platform`
   - Host: `smtp.gmail.com`
   - Port: `587`
   - Username: `sgs.adheesh.kv@gmail.com`
   - Password: `<app-password>`

3. **Save and test**

---

**Go check those fields now and clear any that have invalid values!** 🚀

After clearing, test with:
```bash
python test_email_config.py sgs.adheesh.kv@gmail.com
```
