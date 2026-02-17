# Main.py Router Registration Fix

## Issue Identified
The `main.py` file had incorrect router registration that would cause the application to fail. All routers were incorrectly being registered as `api_router` with invalid tag references.

## What Was Wrong
```python
# INCORRECT - This would fail at startup
app.include_router(api_router, prefix=api_router.prefix, tags=api_router.tags['auth'])
app.include_router(api_router, prefix=api_router.prefix, tags=api_router.tags['workspaces'])
# ... etc for all routers
```

## What Was Fixed
```python
# CORRECT - Individual routers with proper prefixes
app.include_router(auth_router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(workspaces_router, prefix="/api/v1/workspaces", tags=["Workspaces"])
app.include_router(consumers_router, prefix="/api/v1/consumers", tags=["Consumers"])
# ... etc for all routers
```

## API Endpoint Structure After Fix

### Core APIs:
- `/api/v1/auth/*` - Authentication endpoints
- `/api/v1/users/*` - User management
- `/api/v1/workspaces/*` - Workspace management
- `/api/v1/roles/*` - Role management
- `/api/v1/consumers/*` - Consumer management
- `/api/v1/invitations/*` - Invitation management
- `/api/v1/onboarding/*` - Onboarding endpoints

### Studio APIs:
- `/api/v1/agents/*` - Agent management
- `/api/v1/sessions/*` - Session management
- `/api/v1/executions/*` - Execution management
- `/api/v1/templates/*` - Template management
- `/api/v1/studio/builders/*` - Builder orchestration

### Developer APIs:
- `/api/v1/developer/schema/*` - Schema management
- `/api/v1/developer/schema-intelligence/*` - Schema intelligence
- `/api/v1/validation/*` - Validation endpoints

### Platform APIs:
- `/api/v1/platform/*` - Platform admin endpoints
- `/api/v1/webhooks/*` - Webhook endpoints
- `/api/v1/usage/*` - Usage tracking
- `/api/v1/monitoring/*` - Monitoring endpoints
- `/api/v1/settings/*` - Settings endpoints

## Why Studio Routers Don't Have /studio Prefix
The studio-related APIs (agents, sessions, executions, templates) use direct prefixes like `/api/v1/agents` instead of `/api/v1/studio/agents` because:

1. **Cleaner URL design** - Shorter, more intuitive paths
2. **Consistency** - Following common REST API patterns
3. **Simplicity** - Easier for frontend consumption
4. **Direct access** - No need to navigate through nested paths

## Impact
- ✅ Application will start correctly
- ✅ All API endpoints will be accessible at their proper paths
- ✅ Router registration follows FastAPI best practices
- ✅ Menu permissions will align with actual API paths
- ✅ Frontend services will work correctly