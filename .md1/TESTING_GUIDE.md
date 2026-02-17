# 🚀 Complete Testing Guide

## Prerequisites
✅ Docker is running
✅ Infrastructure is up (`docker-compose up -d`)

---

## Step-by-Step Testing Workflow

### Step 1: Create Test Database with Sample Data

This creates a PostgreSQL database with 10 customers, 20 orders, and 50+ order items.

```powershell
cd scripts
python create_test_data.py
```

**Expected Output:**
```
🚀 Starting test data creation...

🗄️  Creating workspace database...
✅ Database 'demo_workspace_db' created
✅ User 'demo_user' created

📊 Creating schema and inserting data...
✅ Inserted 10 customers
✅ Inserted 20 orders
✅ Inserted 60+ order items

📊 TEST DATA SUMMARY
👥 Customers: 10
📦 Orders: 20
📋 Order Items: 60+
```

---

### Step 2: Setup Keycloak

This configures Keycloak with realm, clients, roles, and mappers.

```powershell
python setup_keycloak.py
```

**Expected Output:**
```
🔐 Setting up Keycloak...
✅ Connected to Keycloak
✅ Realm 'ai-platform' created
✅ Frontend client created
✅ Backend client created
🔑 Backend client secret: <COPY THIS>
✅ Realm role created
✅ Client roles created
✅ Protocol mapper created
```

**IMPORTANT:** Copy the client secret and update `.env`:
```
KEYCLOAK_CLIENT_SECRET=<paste-secret-here>
```

---

### Step 3: Create Keycloak User

1. Open Keycloak Admin Console: http://localhost:8080
2. Login: `admin` / `admin123`
3. Select realm: `ai-platform`
4. Go to **Users** → **Add user**
   - Username: `testadmin`
   - Email: `testadmin@example.com`
   - Click **Create**
5. Go to **Credentials** tab
   - Set password: `Test123!`
   - Temporary: **OFF**
   - Click **Set Password**
6. Go to **Role Mappings** tab
   - Assign role: `platform_admin`
7. Go to **Groups** tab
   - Create group: `workspace_demo`
   - Add attributes:
     - `workspace_id`: (will be set after workspace creation)
     - `workspace_status`: `active`

---

### Step 4: Install Backend Dependencies

```powershell
cd ..\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

### Step 5: Start Backend

```powershell
python main.py
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Keep this terminal open!

---

### Step 6: Test API (Using Interactive Docs)

Open a new terminal and navigate to: **http://localhost:8000/docs**

#### 6.1 Get Access Token

Use this curl command (or Postman):

```powershell
curl -X POST "http://localhost:8080/realms/ai-platform/protocol/openid-connect/token" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "client_id=backend-client" `
  -d "client_secret=se2j641SeUdDLDOW4r5wFSSBy6bljrXI" `
  -d "username=testadmin" `
  -d "password=Test123!" `
  -d "grant_type=password"
```

**Copy the `access_token` from the response.**

#### 6.2 Create Workspace

In the API docs (http://localhost:8000/docs):

1. Click **Authorize** button (top right)
2. Paste your access token
3. Click **Authorize**
4. Go to **POST /api/v1/workspaces**
5. Click **Try it out**
6. Use this JSON:

```json
{
  "name": "Demo Corporation",
  "slug": "demo",
  "db_type": "postgresql",
  "db_config": {
    "host": "localhost",
    "port": 5432,
    "database": "demo_workspace_db",
    "username": "demo_user",
    "password": "demo_password",
    "ssl_enabled": false,
    "timeout_seconds": 30
  }
}
```

7. Click **Execute**
8. **Copy the `id` from the response** (this is your workspace_id)

#### 6.3 Update Keycloak Group with Workspace ID

Go back to Keycloak:
1. Go to **Groups** → `workspace_demo`
2. Go to **Attributes** tab
3. Update `workspace_id` with the UUID from step 6.2
4. Click **Save**

#### 6.4 Create Workspace User

Now create a regular user for this workspace:

1. In Keycloak, create another user:
   - Username: `demouser`
   - Email: `demouser@demo.com`
   - Set password: `Demo123!`
2. Assign role: `workspace_admin` (from backend-client)
3. Add to group: `workspace_demo`

#### 6.5 Get Workspace User Token

```powershell
curl -X POST "http://localhost:8080/realms/ai-platform/protocol/openid-connect/token" `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "client_id=backend-client" `
  -d "client_secret=<YOUR_CLIENT_SECRET>" `
  -d "username=demouser" `
  -d "password=Demo123!" `
  -d "grant_type=password"
```

**Use this token for the remaining steps.**

#### 6.6 Upload Schema

1. In API docs, update authorization with new token
2. Go to **POST /api/v1/schema/upload**
3. Click **Try it out**
4. Upload file: `schema_template_v1.csv`
5. Click **Execute**

**Expected Response:**
```json
{
  "version": 2,
  "tables_count": 3,
  "uploaded_at": "2026-02-07T..."
}
```

#### 6.7 Create Agent

1. Go to **POST /api/v1/agents**
2. Click **Try it out**
3. Use this JSON:

```json
{
  "engine_type": "report",
  "name": "Monthly Sales Report",
  "description": "Total sales by customer for last month",
  "user_input": "Show me the total sales amount for each customer in the last month, grouped by customer name and ordered by total amount descending"
}
```

4. Click **Execute**
5. **Copy the `id` from the response** (this is your agent_id)

**This will:**
- Extract intent using GPT-4
- Match to schema
- Generate SQL query
- Validate SQL (3 steps)
- Generate explanation
- Show preview

#### 6.8 Execute Agent

1. Go to **POST /api/v1/executions**
2. Click **Try it out**
3. Use this JSON:

```json
{
  "agent_id": "<paste-agent-id-here>"
}
```

4. Click **Execute**

**Expected Response:**
```json
{
  "id": "...",
  "status": "completed",
  "row_count": 10,
  "execution_time_ms": 234,
  "data": {
    "summary": "This query returns...",
    "table_data": {
      "columns": ["customer_name", "total_sales"],
      "rows": [
        {"customer_name": "John Smith", "total_sales": 4500.00},
        ...
      ]
    },
    "suggested_charts": [...]
  }
}
```

---

## Alternative: Using curl Commands

If you prefer command line:

### Create Workspace
```powershell
curl -X POST "http://localhost:8000/api/v1/workspaces" `
  -H "Authorization: Bearer <TOKEN>" `
  -H "Content-Type: application/json" `
  -d '{
    "name": "Demo Corporation",
    "slug": "demo",
    "db_type": "postgresql",
    "db_config": {
      "host": "localhost",
      "port": 5432,
      "database": "demo_workspace_db",
      "username": "demo_user",
      "password": "demo_password"
    }
  }'
```

### Upload Schema
```powershell
curl -X POST "http://localhost:8000/api/v1/schema/upload" `
  -H "Authorization: Bearer <TOKEN>" `
  -F "file=@schema_template_v1.csv"
```

### Create Agent
```powershell
curl -X POST "http://localhost:8000/api/v1/agents" `
  -H "Authorization: Bearer <TOKEN>" `
  -H "Content-Type: application/json" `
  -d '{
    "engine_type": "report",
    "name": "Sales Report",
    "user_input": "Show total sales by customer"
  }'
```

### Execute Agent
```powershell
curl -X POST "http://localhost:8000/api/v1/executions" `
  -H "Authorization: Bearer <TOKEN>" `
  -H "Content-Type: application/json" `
  -d '{"agent_id": "<AGENT_ID>"}'
```

---

## Verification Checklist

- [ ] Infrastructure running (`docker-compose ps` shows all healthy)
- [ ] Test database created (10 customers, 20 orders)
- [ ] Keycloak configured (realm, clients, roles)
- [ ] Backend running (http://localhost:8000/health returns 200)
- [ ] User created in Keycloak with workspace group
- [ ] Access token obtained
- [ ] Workspace created via API
- [ ] Schema uploaded
- [ ] Agent created (SQL generated by AI)
- [ ] Agent executed (results returned)

---

## Troubleshooting

### Backend won't start
```powershell
# Check PostgreSQL
docker-compose ps postgres

# Check logs
docker-compose logs backend
```

### Token validation fails
- Verify `KEYCLOAK_CLIENT_SECRET` in `.env`
- Check user has `workspace_id` in group attributes
- Verify token hasn't expired (default: 30 min)

### Agent creation fails
- Check OpenAI API key in `.env`
- Verify schema was uploaded
- Check backend logs for errors

### SQL execution fails
- Verify workspace database credentials
- Check user has SELECT permissions
- Verify database exists and has data

---

## Sample Queries to Try

1. **Total Sales by Customer**
   ```
   "Show me total sales for each customer"
   ```

2. **Recent Orders**
   ```
   "List all orders from the last 30 days with customer names"
   ```

3. **Top Products**
   ```
   "What are the top 5 most ordered products by quantity?"
   ```

4. **Customer Analysis**
   ```
   "Show me customers who have placed more than 2 orders"
   ```

5. **Revenue by Month**
   ```
   "Calculate total revenue grouped by month"
   ```

---

## Next Steps

Once everything is working:

1. **Build Frontend UI**
   - Agent creation wizard
   - Execution dashboard
   - Results visualization

2. **Implement Analysis Agent**
   - Rule evaluation
   - Anomaly detection
   - Risk scoring

3. **Add More Features**
   - Scheduled runs
   - Webhooks
   - API keys
   - Billing

4. **Production Deployment**
   - Setup CI/CD
   - Configure SSL
   - Add monitoring
   - Implement backups

---

## Support

- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Keycloak**: http://localhost:8080
- **Logs**: `docker-compose logs -f`
