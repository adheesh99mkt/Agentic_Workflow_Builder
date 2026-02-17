# Dynamic API Service Implementation Guide

## Overview

This document explains the complete dynamic API service implementation that eliminates hardcoded API URLs by using menu-based URL patterns.

## Architecture

### Key Components

1. **Dynamic API Service** (`frontend/src/services/dynamic-api-service.ts`)
   - Core service that resolves URLs based on menu permissions
   - Handles authentication automatically
   - Provides generic API methods (GET, POST, PUT, DELETE)

2. **React Hooks** (`frontend/src/hooks/useDynamicApi.js`)
   - Easy-to-use hooks for common API operations
   - Automatic data fetching and error handling
   - Specialized hooks for different data types

3. **Menu Permission System** (Backend)
   - Database-driven URL patterns
   - Role-based access control
   - Automatic synchronization

## Implementation Details

### 1. Dynamic API Service

The service works by:
1. Looking up menu items in localStorage
2. Finding the URL pattern for a given menu item name
3. Making API calls using the resolved URL
4. Handling authentication automatically

```typescript
// Example usage
const response = await dynamicApiService.getData('view_users');
const createResponse = await dynamicApiService.postData('create_agent', agentData);
```

### 2. React Hooks

Pre-built hooks for common operations:

```javascript
// Fetch users
const { data: users, loading, error, refetch } = useUsers();

// Fetch workspaces with parameters
const { data: workspaces } = useWorkspaces({ limit: 10, offset: 0 });

// Signup (public endpoint)
const { signup, loading, error } = useSignup();
const response = await signup(userData);

// Database operations
const { data: schema } = useDbSchema();
const { data: config } = useDbConfig();
const { data: apiKey } = useApiKey();
```

### 3. Generic Hook Usage

For custom menu items:

```javascript
// Generic usage
const { data, loading, error, refetch, mutate, deleteItem } = useDynamicApi(
  'menu_item_name', 
  true,  // autoFetch
  { limit: 20 }  // initial params
);

// Manual operations
await refetch({ search: 'query' });
await mutate(newData);
await deleteItem();
```

## Menu Permission Structure

### Current Menu Items and URLs

**Administration Category:**
- `view_consumers` → `/api/v1/administration/consumers`
- `view_workspaces` → `/api/v1/administration/workspaces`
- `view_users` → `/api/v1/administration/users`
- `view_roles` → `/api/v1/administration/roles`
- `view_invitations` → `/api/v1/administration/invitations`
- `signup` → `/api/v1/administration/onboarding/signup`

**Studio Category:**
- `view_agents` → `/api/v1/agents`
- `view_templates` → `/api/v1/templates`
- `view_executions` → `/api/v1/executions`
- `view_sessions` → `/api/v1/sessions`
- `view_builders` → `/api/v1/studio/builders`

**Developer Category:**
- `view_db_config` → `/api/v1/developer/schema`
- `view_db_schema` → `/api/v1/developer/schema-intelligence`
- `view_api_key` → `/api/v1/developer/api_key`

**Profile Category:**
- `manage_theme` → `/api/v1/profile/theme`

**Settings Category:**
- `manage_account` → `/api/v1/settings/account`
- `manage_security` → `/api/v1/settings/security`
- `manage_notifications` → `/api/v1/settings/notifications`
- `manage_preferences` → `/api/v1/settings/preferences`

## Backend Integration

### Router Registration

The backend uses proper individual router registration:

```python
# In main.py
app.include_router(auth_router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(workspaces_router, prefix="/api/v1/workspaces", tags=["Workspaces"])
app.include_router(consumers_router, prefix="/api/v1/consumers", tags=["Consumers"])
app.include_router(agents_router, prefix="/api/v1/agents", tags=["Agents"])
# ... etc for all routers
```

### Menu Permission Fix Script

Run the comprehensive fix script to ensure all menu permissions are correct:

```bash
python fix_menu_permissions_comprehensive.py
```

This script:
1. Verifies all MasterPermissionMenu URL patterns
2. Updates MenuItem URL patterns
3. Adds missing menu items
4. Provides verification output

## Usage Examples

### 1. Fetching Data

```javascript
import { useUsers, useWorkspaces } from '../hooks/useDynamicApi';

function UserList() {
  const { data: users, loading, error } = useUsers({ active: true });
  
  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  
  return (
    <ul>
      {users?.map(user => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
}
```

### 2. Creating Data

```javascript
import { useDynamicApi } from '../hooks/useDynamicApi';

function CreateAgent() {
  const { mutate, loading, error } = useDynamicApi('create_agent');
  
  const handleSubmit = async (agentData) => {
    try {
      const response = await mutate(agentData);
      console.log('Agent created:', response.data);
    } catch (err) {
      console.error('Creation failed:', err);
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* form fields */}
      <button type="submit" disabled={loading}>
        {loading ? 'Creating...' : 'Create Agent'}
      </button>
    </form>
  );
}
```

### 3. Public Signup

```javascript
import { useSignup } from '../hooks/useDynamicApi';

function SignupForm() {
  const { signup, loading, error } = useSignup();
  
  const handleSignup = async (userData) => {
    try {
      const response = await signup(userData);
      console.log('Signup successful:', response);
      // Redirect to login or dashboard
    } catch (err) {
      console.error('Signup failed:', err);
    }
  };
  
  return (
    <form onSubmit={handleSignup}>
      {/* signup form fields */}
      <button type="submit" disabled={loading}>
        {loading ? 'Signing up...' : 'Sign Up'}
      </button>
    </form>
  );
}
```

## Error Handling

The service provides comprehensive error handling:

1. **Authentication Errors**: Automatically detected and handled
2. **Network Errors**: Proper error messages and retry logic
3. **API Errors**: Structured error responses with status codes
4. **Menu Permission Errors**: Clear messages when menu items don't exist

## Best Practices

### 1. Menu Item Naming
- Use descriptive, consistent names
- Follow the pattern: `action_resource` (e.g., `view_users`, `create_agent`)
- Match backend permission names exactly

### 2. Data Fetching
- Use `autoFetch: true` for data that should load immediately
- Use `autoFetch: false` for data that should be loaded on demand
- Always handle loading and error states in UI

### 3. Authentication
- Public endpoints (like signup) work without authentication
- Protected endpoints automatically use stored tokens
- Token fallback supports both `access_token` and `authToken` keys

### 4. Performance
- Use query parameters for filtering and pagination
- Implement proper caching strategies
- Handle loading states to improve UX

## Testing

### Backend Testing
```bash
# Test menu permissions
python test_api_menu.py

# Test specific endpoints
curl -X GET "http://localhost:8000/api/v1/administration/users" -H "Authorization: Bearer $TOKEN"
```

### Frontend Testing
```javascript
// Test the dynamic API service
import { dynamicApiService } from '../services/dynamic-api-service';

// Mock menu data
localStorage.setItem('userMenu', JSON.stringify([
  { name: 'view_users', url_pattern: '/api/v1/administration/users' }
]));

// Test API call
const response = await dynamicApiService.getData('view_users');
console.log(response);
```

## Troubleshooting

### Common Issues

1. **"No URL pattern found"**
   - Check that the menu item exists in the database
   - Verify the menu item name matches exactly
   - Run the menu permission fix script

2. **Authentication errors**
   - Ensure user is logged in
   - Check that token is stored correctly
   - Verify token hasn't expired

3. **404 errors**
   - Confirm backend routers are registered correctly
   - Check URL patterns match actual endpoints
   - Verify the backend server is running

4. **TypeScript errors**
   - Use the JavaScript version of hooks if TypeScript is problematic
   - Ensure proper typing in custom implementations

## Next Steps

1. **Integration**: Replace hardcoded API calls with dynamic service
2. **Testing**: Test all menu items and permissions thoroughly
3. **Monitoring**: Add logging and monitoring for API calls
4. **Optimization**: Implement caching and performance improvements
5. **Documentation**: Keep this guide updated with new features

The dynamic API service provides a robust, maintainable solution for API integration that scales with your application's menu structure.