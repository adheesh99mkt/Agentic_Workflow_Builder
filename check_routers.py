#!/usr/bin/env python3
"""
Script to check all registered routers and their prefixes in the backend
"""

import sys
import os

# Add parent directory to Python path for backend module resolution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def check_routers():
    print('=== REGISTERED ROUTER INFORMATION ===')
    print()
    
    # Import main administration module to get the actual router
    from backend.api.administration import administration_router
    print(f'administration_router prefix: {administration_router.prefix}')
    print()
    
    # Import the onboarding router directly
    from backend.api.administration.onboarding import onboarding_router
    print(f'onboarding_router prefix: {getattr(onboarding_router, "prefix", "NO PREFIX")}')
    print()
    
    # Check what routes are available under administration
    print('Routes included in administration_router:')
    for route in administration_router.routes:
        print(f'  - {route.methods} {route.path}')
    print()
    
    # Let's also check the main administration __init__.py router structure
    from backend.api.administration import (
        users_router,
        workspaces_router, 
        roles_router,
        consumers_router,
        invitations_router,
        platform_admin_router
    )
    
    print('Individual administration router prefixes:')
    print(f'  - users_router: {getattr(users_router, "prefix", "NO PREFIX")}')
    print(f'  - workspaces_router: {getattr(workspaces_router, "prefix", "NO PREFIX")}')
    print(f'  - roles_router: {getattr(roles_router, "prefix", "NO PREFIX")}')
    print(f'  - consumers_router: {getattr(consumers_router, "prefix", "NO PREFIX")}')
    print(f'  - invitations_router: {getattr(invitations_router, "prefix", "NO PREFIX")}')
    print(f'  - platform_admin_router: {getattr(platform_admin_router, "prefix", "NO PREFIX")}')
    print(f'  - onboarding_router: {getattr(onboarding_router, "prefix", "NO PREFIX")}')
    print()
    
    print('=== FINAL ENDPOINT PATHS ===')
    print('Based on main.py router registration:')
    print('  Administration APIs (with administration_router prefix "/administration"):')
    print('    - /api/v1/administration/signup (from onboarding_router)')
    print('    - /api/v1/administration/users (from users_router)')
    print('    - /api/v1/administration/workspaces (from workspaces_router)')
    print('    - /api/v1/administration/roles (from roles_router)')
    print('    etc.')
    print()
    
    print('  Standalone APIs (with explicit prefixes):')
    print('    - /api/v1/agents (agents_router)')
    print('    - /api/v1/sessions (sessions_router)')
    print('    - /api/v1/executions (executions_router)')
    print('    - /api/v1/templates (templates_router)')
    print('    - /api/v1/platform (platform_admin_router)')
    print('    etc.')

if __name__ == "__main__":
    check_routers()