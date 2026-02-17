"""
Menu URL Pattern Analysis and Dynamic Routing Implementation
Based on your actual menu structure with hierarchical URL patterns
"""
import json
from typing import Dict, List, Any

# Your actual menu data structure
MENU_DATA = {
    "categories": [
        {
            "id": "cat-dev",
            "name": "view_developer", 
            "display_name": "Developer",
            "url_pattern": "/api/v1/developer",
            "route": "/developer",
            "icon": "Server",
            "parent_id": "cat_developer",
            "display_order": 9,
            "children": [
                {
                    "id": "fb37a5e7-ba4a-41e6-b509-3acd22706c9a",
                    "name": "view_db_config",
                    "display_name": "DB Config",
                    "url_pattern": "/api/v1/developer/db_config",
                    "route": "/developer/db_config", 
                    "icon": "MonitorCog",
                    "parent_id": "d1fa6d53-f9f4-4bfd-abc2-a23f112118e4",
                    "display_order": 10,
                    "children": []
                },
                {
                    "id": "4ab4ada9-dd92-44bc-8b88-bcb5f86f7e39",
                    "name": "view_db_schema",
                    "display_name": "DB Schema",
                    "url_pattern": "/api/v1/developer/db_schema",
                    "route": "/developer/db_schema",
                    "icon": "Database", 
                    "parent_id": "d1fa6d53-f9f4-4bfd-abc2-a23f112118e4",
                    "display_order": 11,
                    "children": []
                },
                {
                    "id": "24cc1cf3-dd42-496f-a53f-cefa09735233",
                    "name": "view_api_key",
                    "display_name": "API Key",
                    "url_pattern": "/api/v1/developer/api_key",
                    "route": "/developer/api_key",
                    "icon": "Key",
                    "parent_id": "d1fa6d53-f9f4-4bfd-abc2-a23f112118e4", 
                    "display_order": 12,
                    "children": []
                }
            ]
        }
    ]
}

def analyze_url_patterns(menu_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Comprehensive analysis of URL patterns and hierarchical structure
    """
    analysis = {
        "url_hierarchy": {},
        "permission_hierarchy": {},
        "route_mapping": {},
        "dynamic_patterns": [],
        "future_expansion": []
    }
    
    def process_category(category: Dict[str, Any]):
        cat_url = category.get("url_pattern", "")
        cat_name = category.get("name", "")
        cat_display = category.get("display_name", "")
        
        # Store category information
        analysis["url_hierarchy"][cat_url] = {
            "type": "category",
            "name": cat_name,
            "display_name": cat_display,
            "base_path": cat_url,
            "items": []
        }
        
        # Process child items
        children = category.get("children", [])
        for child in children:
            process_item(child, cat_url, [cat_name])
    
    def process_item(item: Dict[str, Any], parent_url: str, permission_path: List[str]):
        item_url = item.get("url_pattern", "")
        item_name = item.get("name", "")
        item_display = item.get("display_name", "")
        
        # Store item information
        if item_url:
            analysis["url_hierarchy"][item_url] = {
                "type": "item",
                "name": item_name,
                "display_name": item_display,
                "parent_url": parent_url,
                "full_url": item_url,
                "permission_path": permission_path + [item_name]
            }
            
            # Route mapping
            analysis["route_mapping"][item_url] = {
                "handler_name": f"{item_name}_handler",
                "permissions": permission_path + [item_name],
                "tags": [permission_path[0]] if permission_path else ["API"]
            }
            
            # Dynamic pattern for future expansion
            analysis["dynamic_patterns"].append({
                "base_pattern": item_url,
                "allow_sub_routes": True,
                "permission_template": f"{item_name}_{{action}}"
            })
            
            # Future expansion possibilities
            if not item.get("children"):  # Leaf node - can have sub-actions
                analysis["future_expansion"].append({
                    "parent_url": item_url,
                    "possible_children": [
                        f"{item_url}/create",
                        f"{item_url}/edit",
                        f"{item_url}/delete",
                        f"{item_url}/view"
                    ],
                    "permission_template": f"{item_name}_{{action}}"
                })
        
        # Process nested children
        children = item.get("children", [])
        for child in children:
            process_item(child, item_url, permission_path + [item_name])
    
    # Process all categories
    categories = menu_data.get("categories", [])
    for category in categories:
        process_category(category)
    
    return analysis

def generate_dynamic_routes(analysis: Dict[str, Any]) -> List[str]:
    """
    Generate dynamic route registration code based on analysis
    """
    routes = []
    
    for url_pattern, info in analysis["url_hierarchy"].items():
        if info["type"] == "item":
            handler_name = analysis["route_mapping"][url_pattern]["handler_name"]
            permissions = analysis["route_mapping"][url_pattern]["permissions"]
            tags = analysis["route_mapping"][url_pattern]["tags"]
            
            route_code = f'''
# Route for {info["display_name"]}
@app.get("{url_pattern}", tags={tags})
async def {handler_name}(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check permissions: {permissions}
    required_permissions = {permissions}
    user_permissions = await get_user_permissions(db, current_user.user_id)
    
    if not any(perm in user_permissions for perm in required_permissions) and "*" not in user_permissions:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    # Return data for {info["display_name"]}
    return {{
        "item": "{info["display_name"]}",
        "url": "{url_pattern}",
        "permissions_checked": required_permissions,
        "user_id": str(current_user.user_id)
    }}
'''
            routes.append(route_code)
    
    return routes

def generate_future_route_templates(analysis: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate templates for future route expansion
    """
    templates = {
        "sub_action_routes": [],
        "permission_templates": {},
        "url_pattern_templates": {}
    }
    
    for expansion in analysis["future_expansion"]:
        parent_url = expansion["parent_url"]
        base_name = parent_url.split("/")[-1]  # e.g., "db_config"
        
        # Generate sub-action route templates
        for action in ["create", "edit", "delete", "view"]:
            full_url = f"{parent_url}/{action}"
            handler_name = f"{base_name}_{action}_handler"
            permission_name = f"{base_name}_{action}"
            
            template = {
                "url_pattern": full_url,
                "handler_name": handler_name,
                "permission_name": permission_name,
                "http_method": "POST" if action in ["create", "edit", "delete"] else "GET",
                "description": f"{action.title()} operation for {base_name.replace('_', ' ').title()}"
            }
            
            templates["sub_action_routes"].append(template)
            templates["permission_templates"][permission_name] = {
                "parent_item": base_name,
                "action": action,
                "url_pattern": full_url
            }
    
    return templates

# Run the analysis
if __name__ == "__main__":
    # Analyze your menu structure
    analysis = analyze_url_patterns(MENU_DATA)
    
    print("=== MENU URL PATTERN ANALYSIS ===")
    print(json.dumps(analysis, indent=2, default=str))
    
    print("\n=== GENERATED ROUTE CODE ===")
    routes = generate_dynamic_routes(analysis)
    for route in routes[:2]:  # Show first 2 routes as example
        print(route)
    
    print("\n=== FUTURE EXPANSION TEMPLATES ===")
    templates = generate_future_route_templates(analysis)
    print(json.dumps(templates, indent=2, default=str))
    
    # Save analysis for reference
    with open("menu_analysis.json", "w") as f:
        json.dump(analysis, f, indent=2, default=str)
    
    with open("route_templates.json", "w") as f:
        json.dump(templates, f, indent=2, default=str)