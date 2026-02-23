# API Endpoint Mapping and Fix Guide

## Current Issue Analysis

The frontend is calling `/api/v1/users/me` but the backend expects `/api/v1/users/me` or similar structured endpoints.

## Frontend API Calls Found

From the code analysis, here are the frontend API calls:

### User Service (userService.ts):
- `getCurrentUserInfo()` → `/users/me`
- `listUsers()` → `/users/`
- `createUser()` → `/users/`

### Authentication Hooks (useAuth.ts):
- `useCurrentUser()` → calls `userService.getCurrentUserInfo()`
- `useUserMenu()` → `/api/v1/users/me/menu`

### Dynamic API Service:
- Uses URL patterns from menu system
- Constructs URLs based on `url_pattern` from menu items

## Backend API Structure Analysis

From the backend code, the actual routes are:

### Administration Module:
- `/api/v1/users/` (users router)
- `/api/v1/users/me` (should exist but has issues)
- `/api/v1/users/me/menu` (menu endpoint)

### Profile Module:
- `/api/v1/view` (user profile)
- `/api/v1/theme` (theme settings)

### Other Modules:
- `/api/v1/*` (agents, builders, templates)
- `/api/v1/*` (schema, config, etc.)
- `/api/v1/*` (dashboard, sessions, usage)

## Required Fixes

### 1. Fix the `/api/v1/users/me` endpoint

The frontend expects this endpoint to exist, but it doesn't. We need to either:

**Option A: Create the missing endpoint**
Add a route handler for `/api/v1/users/me` that proxies to the administration users endpoint.

**Option B: Update frontend calls**
Change all frontend calls from `/api/v1/users/me` to `/api/v1/users/me`.

### 2. Menu System Integration

The menu system provides URL patterns that should be used by the frontend:
- Menu items contain `url_pattern` field
- Frontend should use these patterns instead of hardcoded URLs
- This provides better maintainability and consistency

## Recommended Solution

### Backend Changes Required:

1. **Add missing user endpoints:**
```python
# In backend/api/users.py
@users_router.get("/me")
async def get_current_user_info(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get current user information"""
    # Implementation to return user info with menu items
    pass

@users_router.get("/me/menu")
async def get_current_user_menu(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get current user menu"""
    # Implementation to return menu structure
    pass
```

2. **Add legacy endpoint support:**
```python
# In main.py or a compatibility router
@app.get("/api/v1/users/me")
async def legacy_get_current_user(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Legacy endpoint for backward compatibility"""
    # Redirect or proxy to /api/v1/users/me
    pass
```

### Frontend Changes Required:

1. **Update API service to use menu-driven URLs:**
```typescript
// Instead of hardcoded URLs, use menu patterns
const getCurrentUser = async () => {
    // Get URL from menu system
    const urlPattern = dynamicApiService.getUrlPattern('view_profile');
    // Use the actual URL pattern from menu
    return api.get(urlPattern);
};
```

2. **Implement proper error handling:**
```typescript
// Add fallback logic for missing endpoints
const safeApiCall = async (menuItemName: string, fallbackUrl: string) => {
    try {
        const urlPattern = dynamicApiService.getUrlPattern(menuItemName);
        if (urlPattern) {
            return await api.get(urlPattern);
        }
    } catch (error) {
        // Fallback to direct URL if menu pattern fails
        return await api.get(fallbackUrl);
    }
};
```

## Implementation Priority

1. **Immediate Fix:** Add the missing `/api/v1/users/me` endpoint
2. **Short-term:** Update frontend to use menu-driven URLs
3. **Long-term:** Implement comprehensive API versioning and documentation

## Testing Plan

### API Endpoint Verification:
- [ ] `/api/v1/users/me` returns user info (200 OK)
- [ ] `/api/v1/users/me/menu` returns menu structure (200 OK)
- [ ] `/api/v1/users/me` works as expected
- [ ] All frontend API calls resolve correctly

### Integration Testing:
- [ ] User authentication flow works
- [ ] Menu loading works after login
- [ ] Profile information loads correctly
- [ ] All CRUD operations function properly

## Rollback Plan

If issues occur:
1. Revert to previous working state
2. Use temporary hardcoded endpoints
3. Implement logging to track failed API calls
4. Create monitoring for API endpoint health

This approach ensures both immediate functionality and long-term maintainability.