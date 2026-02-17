# ✅ SETUP INSTRUCTIONS - Updated

## 🎯 Two Options to Setup Keycloak

### **Option 1: Manual Setup (Recommended - 10 minutes)**

Follow the detailed guide: **`KEYCLOAK_SETUP.md`**

This is the easiest approach - just follow the step-by-step instructions with screenshots.

**Steps:**
1. Open http://localhost:8080
2. Login as admin
3. Create realm, clients, roles (all in the guide)
4. Create test user
5. Get access token

✅ **No dependencies needed**  
✅ **Visual step-by-step**  
✅ **Works every time**

---

### **Option 2: Automated Script (Advanced)**

If you want to use the automated script:

```powershell
# Install dependencies (may fail on Windows)
pip install python-keycloak python-dotenv requests

# Run script
python scripts\setup_keycloak.py
```

⚠️ **Note**: The script requires `python-keycloak` which may have installation issues on Windows. If it fails, use Option 1 (manual setup).

---

## 🚀 Quick Start (After Keycloak Setup)

### 1. Update .env with Client Secret

After Keycloak setup, copy the client secret to `.env`:

```bash
KEYCLOAK_CLIENT_SECRET=<your-client-secret-from-keycloak>
```

### 2. Start Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3. Get Access Token

```powershell
curl -X POST "http://localhost:8080/realms/ai-platform/protocol/openid-connect/token" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "client_id=backend-client" `
  -d "client_secret=<YOUR_CLIENT_SECRET>" `
  -d "username=testadmin" `
  -d "password=Test123!" `
  -d "grant_type=password"
```

**Copy the `access_token` from the response!**

### 4. Test API

Open: **http://localhost:8000/docs**

1. Click **Authorize** button
2. Paste your access token
3. Click **Authorize**
4. Try **GET /health** to verify it works

---

## 📋 What's Already Done

✅ Infrastructure running (PostgreSQL, Keycloak, Redis)  
✅ Test database created (10 customers, 20 orders, 60+ items)  
✅ Backend code complete  
✅ Documentation ready  

---

## 📁 Documentation Files

| File | Purpose | When to Read |
|------|---------|--------------|
| **KEYCLOAK_SETUP.md** | Manual Keycloak setup | **START HERE** |
| **TESTING_GUIDE.md** | Complete API testing | After Keycloak setup |
| **QUICK_REFERENCE.md** | Commands & troubleshooting | When you need help |
| **ARCHITECTURE.md** | System design | To understand architecture |
| **IMPLEMENTATION_GUIDE.md** | Technical details | For customization |

---

## 🎯 Complete Workflow

```
1. Setup Keycloak (KEYCLOAK_SETUP.md)
         ↓
2. Update .env with client secret
         ↓
3. Start backend (python main.py)
         ↓
4. Get access token (curl command)
         ↓
5. Test API (http://localhost:8000/docs)
         ↓
6. Create workspace
         ↓
7. Upload schema
         ↓
8. Create agent (AI generates SQL!)
         ↓
9. Execute agent
         ↓
10. View results! 🎉
```

---

## 🔗 Important URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| **Keycloak Admin** | http://localhost:8080 | admin / admin123 |
| **Backend API** | http://localhost:8000 | Token required |
| **API Docs** | http://localhost:8000/docs | Token required |
| **Health Check** | http://localhost:8000/health | Public |

---

## 📊 Test Database Info

**Connection Details:**
- Host: `localhost`
- Port: `5432`
- Database: `demo_workspace_db`
- Username: `demo_user`
- Password: `demo_password`

**Sample Data:**
- 👥 10 Customers
- 📦 20 Orders (last 90 days)
- 📋 60+ Order Items

---

## 🎓 Sample Queries to Try

Once you create an agent, try these natural language queries:

1. **"Show me total sales for each customer"**
2. **"List all orders from the last 30 days with customer names"**
3. **"What are the top 5 most ordered products?"**
4. **"Show customers who have placed more than 2 orders"**
5. **"Calculate total revenue grouped by month"**

The AI will:
- ✅ Extract your intent
- ✅ Match to schema
- ✅ Generate SQL
- ✅ Validate query
- ✅ Show preview
- ✅ Return results

---

## 🚨 Troubleshooting

### "Cannot connect to backend"
```powershell
# Check if backend is running
curl http://localhost:8000/health
```

### "Token validation failed"
- Verify `KEYCLOAK_CLIENT_SECRET` in `.env`
- Check token hasn't expired (5 min default)
- Ensure user has `platform_admin` role

### "Schema upload fails"
- Verify you're using `schema_template_v1.csv`
- Check token has `workspace_admin` role
- Ensure workspace was created first

---

## 🎉 Success Indicators

You'll know everything is working when:

✅ Health endpoint returns `{"status": "healthy"}`  
✅ Token request returns `access_token`  
✅ API docs show "Authorized" after login  
✅ Workspace creation succeeds  
✅ Schema upload succeeds  
✅ Agent creation generates SQL  
✅ Agent execution returns data  

---

## 📞 Need Help?

1. **Read**: `KEYCLOAK_SETUP.md` for Keycloak setup
2. **Read**: `TESTING_GUIDE.md` for API testing
3. **Check**: `QUICK_REFERENCE.md` for commands
4. **View**: Backend logs in terminal
5. **Test**: http://localhost:8000/health

---

## 🏆 What You're Building

An enterprise AI platform that:
- 🔐 Securely isolates workspaces
- 🤖 Generates SQL from natural language
- 🛡️ Sandboxes all queries
- 📊 Validates everything
- 📝 Logs all actions
- 🔌 Supports plugins
- 🌐 Provides REST API

---

**Next Step**: Open `KEYCLOAK_SETUP.md` and follow the manual setup guide! ⭐

**Estimated time: 10 minutes to first API call** ⏱️
