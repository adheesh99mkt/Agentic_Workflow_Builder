# 🚀 Quick Reference Guide

## Essential Commands

### Start Infrastructure
```powershell
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Backend
```powershell
# Setup virtual environment
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run backend
python main.py

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```powershell
cd frontend
npm install
npm run dev
```

### Keycloak Setup
```powershell
cd scripts
python setup_keycloak.py
```

---

## Important URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| Backend API | http://localhost:8000 | N/A |
| API Docs | http://localhost:8000/docs | N/A |
| Keycloak Admin | http://localhost:8080 | admin / admin123 |
| PostgreSQL | localhost:5432 | platform_admin / changeme123 |
| Redis | localhost:6379 | N/A |
| Frontend | http://localhost:3000 | N/A |

---

## Environment Variables Quick Reference

### Required
```bash
DATABASE_URL=postgresql://platform_admin:changeme123@localhost:5432/ai_platform
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_CLIENT_SECRET=<from setup_keycloak.py>
OPENAI_API_KEY=<your-key>
SECRET_KEY=<generate with: openssl rand -hex 32>
ENCRYPTION_KEY=<generate with: openssl rand -hex 32>
```

### Optional
```bash
BACKEND_PORT=8000
MAX_QUERY_TIMEOUT_SECONDS=30
MAX_QUERY_ROWS=10000
MAX_PREVIEW_ROWS=5
MAX_SQL_RETRIES=3
```

---

## API Quick Reference

### Authentication
All requests (except /health, /docs) require JWT token:
```bash
Authorization: Bearer <jwt_token>
```

### Create Workspace
```bash
POST /api/v1/workspaces
{
  "name": "Acme Corp",
  "slug": "acme",
  "db_type": "postgresql",
  "db_config": {
    "host": "localhost",
    "port": 5432,
    "database": "acme_db",
    "username": "acme_user",
    "password": "password"
  }
}
```

### Upload Schema
```bash
POST /api/v1/schema/upload
Content-Type: multipart/form-data
file: schema.csv
```

### Create Agent
```bash
POST /api/v1/agents
{
  "engine_type": "report",
  "name": "Sales Report",
  "description": "Monthly sales analysis",
  "user_input": "Show total sales by customer for last month"
}
```

### Execute Agent
```bash
POST /api/v1/executions
{
  "agent_id": "<uuid>"
}
```

---

## Database Quick Reference

### Connect to PostgreSQL
```powershell
docker exec -it ai-platform-db psql -U platform_admin -d ai_platform
```

### Useful Queries
```sql
-- List all workspaces
SELECT id, name, slug, status FROM workspaces;

-- List users in a workspace
SELECT email, role, is_active FROM users WHERE workspace_id = '<uuid>';

-- List agents
SELECT name, engine_type, status FROM agents;

-- View recent executions
SELECT agent_id, status, row_count, execution_time_ms, created_at 
FROM agent_executions 
ORDER BY created_at DESC 
LIMIT 10;

-- Check RLS policies
SELECT schemaname, tablename, policyname 
FROM pg_policies 
WHERE schemaname = 'public';
```

---

## Schema CSV Format

### Required Columns (in order)
1. table_name
2. table_description
3. column_name
4. column_type
5. is_primary_key
6. is_foreign_key
7. fk_table
8. fk_column
9. is_nullable
10. json_structure
11. column_description

### Example Row
```csv
customers,Customer data,customer_id,integer,true,false,,,false,,Unique customer ID
customers,Customer data,email,varchar(255),false,false,,,false,,Customer email
orders,Order data,order_id,integer,true,false,,,false,,Unique order ID
orders,Order data,customer_id,integer,false,true,customers,customer_id,false,,FK to customer
```

---

## Keycloak Configuration

### Realm
- Name: `ai-platform`

### Clients
- `frontend-client` (Public, PKCE)
- `backend-client` (Confidential, Service Account)

### Roles
- Realm: `platform_admin`
- Client (backend-client):
  - `workspace_admin`
  - `workspace_user`
  - `workspace_analyst`
  - `workspace_viewer`

### Groups
- Format: `workspace_<slug>`
- Attributes:
  - `workspace_id`: UUID
  - `workspace_status`: active/suspended/inactive

### Token Claims
- `sub`: User ID (Keycloak ID)
- `workspace_id`: Workspace UUID (from group attribute)
- `roles`: Array of role names
- `email`: User email
- `preferred_username`: Username

---

## Troubleshooting

### Backend won't start
```powershell
# Check if PostgreSQL is running
docker-compose ps postgres

# Check database connection
docker exec -it ai-platform-db psql -U platform_admin -d ai_platform -c "SELECT 1;"

# Check environment variables
cat .env

# Check logs
docker-compose logs backend
```

### Keycloak setup fails
```powershell
# Check if Keycloak is running
docker-compose ps keycloak

# Check Keycloak logs
docker-compose logs keycloak

# Wait for Keycloak to be fully ready (can take 1-2 minutes)
docker-compose logs -f keycloak | grep "Started"
```

### JWT validation fails
- Check `KEYCLOAK_CLIENT_SECRET` in `.env`
- Verify token has `workspace_id` claim
- Check token expiration
- Verify user exists in `users` table
- Verify workspace exists in `workspaces` table

### RLS not working
```sql
-- Check if RLS is enabled
SELECT tablename, rowsecurity 
FROM pg_tables 
WHERE schemaname = 'public';

-- Check if policies exist
SELECT * FROM pg_policies WHERE schemaname = 'public';

-- Manually set workspace context
SET app.current_workspace = '<workspace_uuid>';
```

### SQL execution fails
- Check DB credentials in workspace's `db_config`
- Verify read-only user has SELECT permissions
- Check query doesn't contain DDL/DML
- Verify timeout settings
- Check for system table access

---

## Common Workflows

### Onboard New Workspace
1. Create workspace in platform DB
2. Create Keycloak group: `workspace_<slug>`
3. Set group attributes: `workspace_id`, `workspace_status`
4. Create workspace admin user in Keycloak
5. Add user to workspace group
6. Assign `workspace_admin` role
7. User logs in and uploads schema
8. User creates agents

### Create Custom Agent
1. User provides natural language description
2. System extracts intent (LLM)
3. System matches to schema
4. System generates SQL (LLM)
5. System validates SQL (3 steps)
6. System generates explanation (LLM)
7. System shows preview (5 rows)
8. User confirms
9. System stores workflow

### Execute Agent
1. User selects agent
2. System loads workflow
3. System connects to workspace DB
4. System executes SQL (read-only)
5. System generates output
6. System logs execution
7. User views results

---

## Security Best Practices

### DO
✅ Always use JWT tokens
✅ Set RLS context before queries
✅ Use read-only DB credentials
✅ Encrypt sensitive data
✅ Validate all inputs
✅ Log all actions
✅ Use HTTPS in production
✅ Rotate secrets regularly

### DON'T
❌ Trust workspace_id from request body
❌ Store passwords in plaintext
❌ Allow DDL/DML in queries
❌ Skip token validation
❌ Expose internal errors to users
❌ Use admin credentials for queries
❌ Allow unlimited query execution
❌ Skip audit logging

---

## Performance Tips

1. **Database**
   - Use connection pooling
   - Add indexes on frequently queried columns
   - Use EXPLAIN to analyze query plans
   - Set appropriate timeouts

2. **API**
   - Enable response compression
   - Use pagination for large result sets
   - Cache schema metadata
   - Use async/await properly

3. **Queries**
   - Limit result sets
   - Use appropriate JOINs
   - Avoid SELECT *
   - Use prepared statements

---

## Monitoring Checklist

- [ ] API response times
- [ ] Database connection pool usage
- [ ] Query execution times
- [ ] Error rates
- [ ] Token validation failures
- [ ] RLS policy violations
- [ ] Disk usage
- [ ] Memory usage
- [ ] CPU usage
- [ ] Network latency

---

## Backup Strategy

### Database
```bash
# Backup platform database
docker exec ai-platform-db pg_dump -U platform_admin ai_platform > backup.sql

# Restore
docker exec -i ai-platform-db psql -U platform_admin ai_platform < backup.sql
```

### Keycloak
```bash
# Export realm
docker exec ai-platform-keycloak /opt/keycloak/bin/kc.sh export --dir /tmp/export --realm ai-platform

# Import realm
docker exec ai-platform-keycloak /opt/keycloak/bin/kc.sh import --dir /tmp/export
```

---

## Support Contacts

- **Documentation**: See README.md, ARCHITECTURE.md, IMPLEMENTATION_GUIDE.md
- **API Docs**: http://localhost:8000/docs
- **Logs**: `docker-compose logs -f`
- **Health Check**: http://localhost:8000/health
