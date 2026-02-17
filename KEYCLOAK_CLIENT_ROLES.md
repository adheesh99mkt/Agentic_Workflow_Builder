# Keycloak Client Role Implementation Guide

## Overview

This document describes the implementation of mandatory client role assignment for user creation in Keycloak. Every user created through our API must be assigned exactly one of three client roles from the `backend-client` in the `ai-platform` realm.

## Mandatory Client Roles

The system enforces that every user must have exactly one of these three client roles:

1. **`consumer_admin`** - For users who manage entire consumer organizations
2. **`workspace_admin`** - For users who manage specific workspaces  
3. **`workspace_user`** - For regular users within workspaces

## Keycloak Configuration

### Realm
- **Realm Name**: `ai-platform`
- **Target**: All role assignments happen in this realm

### Client
- **Client Name**: `backend-client` 
- **Type**: Confidential client
- **Purpose**: Backend service authentication and authorization

## Implementation Details

### 1. Keycloak Client Service (`keycloak_client.py`)

The `KeycloakManager` class has been enhanced with a robust `assign_client_role` method:

```python
def assign_client_role(self, user_id: str, role_name: str, client_id: str = None) -> bool:
    """
    Assigns a client role to a user in Keycloak for the ai-platform realm.
    
    Args:
        user_id: Keycloak user UUID
        role_name: Role name (must be one of: 'consumer_admin', 'workspace_admin', 'workspace_user')
        client_id: Optional client ID. If not provided, uses backend-client from settings
    
    Returns:
        True if successful, False otherwise
    """
```

**Key Features:**
- Validates role names against allowed list
- Uses correct client (`backend-client`) and realm (`ai-platform`)
- Provides detailed logging with emojis for success/failure
- Handles errors gracefully

### 2. API Endpoints Updated

All user creation endpoints now enforce mandatory client role assignment:

#### Signup Endpoint (`auth.py`)
```python
# STEP 4: Assign role in Keycloak (Mandatory - exactly one client role)
try:
    # Validate that the role is one of the allowed client roles
    allowed_client_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
    if role.keycloak_role_name not in allowed_client_roles:
        raise ValueError(f"Invalid client role: {role.keycloak_role_name}")
    
    # Assign the client role from backend-client in ai-platform realm
    role_assigned = keycloak_client.assign_client_role(
        user_id=str(kc_user_uuid),
        role_name=role.keycloak_role_name
    )
    
    if not role_assigned:
        raise Exception(f"Failed to assign client role '{role.keycloak_role_name}'")
        
    logger.info(f"✅ Assigned mandatory client role '{role.keycloak_role_name}' from '{settings.keycloak_backend_client_id}' to user {request.email} in realm '{settings.keycloak_realm}'")

except Exception as e:
    # Rollback and error handling...
```

#### Invitation Endpoints (`invitations.py`, `administration/invitations.py`)
Similar mandatory role assignment logic applied to all invitation flows.

### 3. Setup Scripts

#### `setup_keycloak.py` (Modified)
Updated to create only the 3 mandatory client roles:
```python
client_roles = [
    "consumer_admin",
    "workspace_admin", 
    "workspace_user"
]
```

#### `setup_mandatory_client_roles.py` (New)
Dedicated script to ensure correct client roles exist:
- Verifies `backend-client` exists
- Creates missing mandatory roles
- Removes incorrect roles
- Validates final configuration

#### `test_keycloak_client_roles.py` (New)  
Comprehensive test script that:
- Tests Keycloak admin connection
- Verifies client role existence
- Tests user creation with role assignment
- Provides detailed troubleshooting

## Usage Examples

### 1. Setting up the Environment

```bash
# 1. Ensure Keycloak is running
# 2. Update .env with correct Keycloak settings:
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=ai-platform
KEYCLOAK_BACKEND_CLIENT_ID=backend-client
KEYCLOAK_ADMIN_USER=admin
KEYCLOAK_ADMIN_PASSWORD=admin123

# 3. Setup the realm and client (if not already done)
python scripts/setup_keycloak.py

# 4. Setup mandatory client roles
python setup_mandatory_client_roles.py

# 5. Test the configuration
python test_keycloak_client_roles.py
```

### 2. Creating Users via API

#### Signup (consumer_admin)
```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "new.user@example.com",
    "password": "SecurePassword123!",
    "name": "New User",
    "role_name": "consumer_admin"
  }'
```

#### Invitation (workspace_admin or workspace_user)
```bash
curl -X POST http://localhost:8000/api/invitations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <admin_token>" \
  -d '{
    "email": "invitee@example.com",
    "name": "Invited User",
    "role_name": "workspace_admin",
    "workspace_id": "<workspace_uuid>"
  }'
```

## Validation and Error Handling

### Role Validation
- All endpoints validate that the role is one of the 3 allowed client roles
- Invalid roles result in `400 Bad Request` errors
- Detailed error messages indicate which roles are allowed

### Assignment Validation
- Role assignment is mandatory - failure results in user creation rollback
- Detailed logging shows success/failure of each assignment attempt
- Cleanup of partially created users on failure

### Error Responses
```json
{
  "detail": "Failed to assign mandatory user role: Invalid client role: invalid_role. Must be one of: ['consumer_admin', 'workspace_admin', 'workspace_user']"
}
```

## Troubleshooting

### Common Issues

1. **Client not found**
   ```
   Client 'backend-client' not found in Keycloak realm 'ai-platform'
   ```
   **Solution**: Run `python scripts/setup_keycloak.py` to create the client

2. **Role not found**
   ```
   Client role 'consumer_admin' not found in client 'backend-client'
   ```
   **Solution**: Run `python setup_mandatory_client_roles.py` to create missing roles

3. **Permission denied**
   ```
   403 Forbidden: Insufficient permissions
   ```
   **Solution**: Verify admin credentials in `.env` file

### Testing Commands

```bash
# Test Keycloak connection and role assignment
python test_keycloak_client_roles.py

# Setup/verify mandatory client roles
python setup_mandatory_client_roles.py

# Check existing roles in Keycloak
python -c "
from services.keycloak_client import keycloak_client
from config import settings
client_id = keycloak_client.admin.get_client_id(settings.keycloak_backend_client_id)
roles = keycloak_client.admin.get_client_roles(client_id)
for role in roles:
    print(f'{role['name']}: {role['description']}')
"
```

## Security Considerations

1. **Role Assignment**: Only 3 specific client roles are allowed
2. **Client Scope**: Roles assigned at client level, not realm level
3. **Validation**: All role assignments are validated server-side
4. **Logging**: Detailed audit trail of all role assignments
5. **Rollback**: Failed assignments trigger user creation rollback

## Future Enhancements

1. **Role Hierarchy**: Implement role inheritance rules
2. **Bulk Operations**: Support for bulk user creation with roles
3. **Role Mapping**: Dynamic mapping between application roles and Keycloak roles
4. **Audit Trail**: Enhanced logging for compliance requirements

## References

- [Keycloak Admin REST API Documentation](https://www.keycloak.org/docs-api/22.0.1/rest-api/)
- [Keycloak Client Role Management](https://www.keycloak.org/docs/latest/server_admin/#client-roles)
- [Python Keycloak Library](https://github.com/marcospereirampj/python-keycloak)