import asyncio
from services.keycloak_client import keycloak_client

async def check_flow_executors():
    if not keycloak_client.admin: return
    
    # Get authentication flows
    flows = keycloak_client.admin.get_authentication_flows()
    dg_flow = None
    for f in flows:
        if f['alias'] == 'direct grant':
            dg_flow = f
            break
    
    if not dg_flow:
        print("Could not find 'direct grant' flow")
        return

    print(f"FLOW: {dg_flow['alias']} ({dg_flow['id']})")
    
    # Get executors for this flow
    executors = keycloak_client.admin.get_authentication_flow_executions('direct grant')
    for ex in executors:
        print(f"Execution: {ex['displayName']} | Requirement: {ex['requirement']}")

if __name__ == "__main__":
    asyncio.run(check_flow_executors())
