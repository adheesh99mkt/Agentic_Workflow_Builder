"""
Script to check all router prefixes to ensure they're properly configured
"""

def check_router_prefixes():
    print("=== CHECKING ROUTER PREFIXES ===")
    
    # Check auth router
    from backend.api.profile.auth import auth_router
    print(f"auth_router prefix: '{getattr(auth_router, 'prefix', 'NO PREFIX')}'")
    
    # Check administration routers
    from backend.api.administration.users import users_router
    print(f"users_router prefix: '{getattr(users_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.administration.workspaces import workspaces_router
    print(f"workspaces_router prefix: '{getattr(workspaces_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.administration.roles import roles_router
    print(f"roles_router prefix: '{getattr(roles_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.administration.consumers import consumers_router
    print(f"consumers_router prefix: '{getattr(consumers_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.administration.invitations import invitations_router
    print(f"invitations_router prefix: '{getattr(invitations_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.administration.platform_admin import platform_admin_router
    print(f"platform_admin_router prefix: '{getattr(platform_admin_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.administration.onboarding import onboarding_router
    print(f"onboarding_router prefix: '{getattr(onboarding_router, 'prefix', 'NO PREFIX')}'")
    
    # Check studio routers
    from backend.api.studio.agents import agents_router
    print(f"agents_router prefix: '{getattr(agents_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.studio.executions import executions_router
    print(f"executions_router prefix: '{getattr(executions_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.studio.templates import templates_router
    print(f"templates_router prefix: '{getattr(templates_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.studio.builders import builders_router
    print(f"builders_router prefix: '{getattr(builders_router, 'prefix', 'NO PREFIX')}'")
    
    # Check developer routers
    from backend.api.developer.schema import schema_router
    print(f"schema_router prefix: '{getattr(schema_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.developer.schema_intelligence import schema_intelligence_router
    print(f"schema_intelligence_router prefix: '{getattr(schema_intelligence_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.developer.validation import validation_router
    print(f"validation_router prefix: '{getattr(validation_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.developer.webhooks import webhooks_router
    print(f"webhooks_router prefix: '{getattr(webhooks_router, 'prefix', 'NO PREFIX')}'")
    
    # Check home routers
    from backend.api.home.sessions import sessions_router
    print(f"sessions_router prefix: '{getattr(sessions_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.home.monitoring import monitoring_router
    print(f"monitoring_router prefix: '{getattr(monitoring_router, 'prefix', 'NO PREFIX')}'")
    
    from backend.api.home.usage import usage_router
    print(f"usage_router prefix: '{getattr(usage_router, 'prefix', 'NO PREFIX')}'")
    
    # Check settings router
    from backend.api.settings.settings import settings_router
    print(f"settings_router prefix: '{getattr(settings_router, 'prefix', 'NO PREFIX')}'")

if __name__ == "__main__":
    check_router_prefixes()