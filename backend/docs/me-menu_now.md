{
    "menu": [
        {
            "id": "cat_home",
            "name": "home",
            "display_name": "Home",
            "route": "/home",
            "icon": "LayoutDashboard",
            "children": [
                {
                    "id": "01995ff5-49af-49d1-80a9-6ffd8b9d85c1",
                    "name": "view_dashboard",
                    "display_name": "Dashboard",
                    "url_pattern": "/api/v1/dashboard",
                    "route": "/dashboard",
                    "icon": "LayoutDashboard",
                    "parent_id": "cat_home",
                    "display_order": 1,
                    "children": []
                }
            ]
        },
        {
            "id": "cat_studio",
            "name": "studio",
            "display_name": "Studio",
            "route": "/studio",
            "icon": "BotIcon",
            "children": [
                {
                    "id": "9164b3ab-a7be-46c1-bcf7-0f076b0f3d6e",
                    "name": "view_studio",
                    "display_name": "Studio",
                    "url_pattern": "/api/v1/studio",
                    "route": "/studio",
                    "icon": "BotIcon",
                    "parent_id": "cat_studio",
                    "display_order": 2,
                    "children": []
                },
                {
                    "id": "53a57289-2a9c-4617-bb87-259196518040",
                    "name": "view_agents",
                    "display_name": "Agents",
                    "url_pattern": "/api/v1/studio/agents",
                    "route": "/studio/agents",
                    "icon": "BotIcon",
                    "parent_id": "cat_studio",
                    "display_order": 3,
                    "children": []
                },
                {
                    "id": "0d2fc1e1-1e09-44e0-a29d-09ef30b36983",
                    "name": "view_templates",
                    "display_name": "Templates",
                    "url_pattern": "/api/v1/studio/templates",
                    "route": "/studio/templates",
                    "icon": "TemplateIcon",
                    "parent_id": "cat_studio",
                    "display_order": 8,
                    "children": []
                }
            ]
        },
        {
            "id": "cat_developer",
            "name": "developer",
            "display_name": "Developer",
            "route": "/developer",
            "icon": "Server",
            "children": [
                {
                    "id": "d1fa6d53-f9f4-4bfd-abc2-a23f112118e4",
                    "name": "view_developer",
                    "display_name": "Developer",
                    "url_pattern": "/api/v1/developer",
                    "route": "/developer",
                    "icon": "Server",
                    "parent_id": "cat_developer",
                    "display_order": 11,
                    "children": []
                },
                {
                    "id": "fb37a5e7-ba4a-41e6-b509-3acd22706c9a",
                    "name": "view_db_config",
                    "display_name": "DB Config",
                    "url_pattern": "/api/v1/developer/db_config",
                    "route": "/developer/db_config",
                    "icon": "Database",
                    "parent_id": "cat_developer",
                    "display_order": 12,
                    "children": []
                },
                {
                    "id": "4ab4ada9-dd92-44bc-8b88-bcb5f86f7e39",
                    "name": "view_db_schema",
                    "display_name": "DB Schema",
                    "url_pattern": "/api/v1/developer/db_schema",
                    "route": "/developer/db_schema",
                    "icon": "Database",
                    "parent_id": "cat_developer",
                    "display_order": 14,
                    "children": []
                },
                {
                    "id": "24cc1cf3-dd42-496f-a53f-cefa09735233",
                    "name": "view_api_key",
                    "display_name": "API Key",
                    "url_pattern": "/api/v1/developer/api_key",
                    "route": "/developer/api_key",
                    "icon": "Key",
                    "parent_id": "cat_developer",
                    "display_order": 16,
                    "children": []
                }
            ]
        },
        {
            "id": "cat_administration",
            "name": "administration",
            "display_name": "Administration",
            "route": "/administration",
            "icon": "Building2",
            "children": [
                {
                    "id": "5ad823b3-cbca-4a1e-859a-ff1d8d837e38",
                    "name": "view_administration",
                    "display_name": "Administration",
                    "url_pattern": "/api/v1/administration",
                    "route": "/administration",
                    "icon": "Building2",
                    "parent_id": "cat_administration",
                    "display_order": 18,
                    "children": []
                },
                {
                    "id": "8c6058e4-2aec-4938-9d44-4d927285f77d",
                    "name": "view_workspaces",
                    "display_name": "Workspaces",
                    "url_pattern": "/api/v1/administration/workspaces",
                    "route": "/administration/workspaces",
                    "icon": "BuildingIcon",
                    "parent_id": "cat_administration",
                    "display_order": 21,
                    "children": []
                },
                {
                    "id": "30a3f816-c0eb-4d4a-b220-f74fa47d0abc",
                    "name": "view_users",
                    "display_name": "Users",
                    "url_pattern": "/api/v1/administration/users",
                    "route": "/administration/users",
                    "icon": "UserIcon",
                    "parent_id": "cat_administration",
                    "display_order": 23,
                    "children": []
                }
            ]
        },
        {
            "id": "cat_profile",
            "name": "profile",
            "display_name": "Profile",
            "route": "/profile",
            "icon": "UserIcon",
            "children": [
                {
                    "id": "65b73fd7-6211-43c9-9f38-c80d9c5ebbfb",
                    "name": "view_profile",
                    "display_name": "View Profile",
                    "url_pattern": "/api/v1/profile/view",
                    "route": "/profile/view",
                    "icon": "UserIcon",
                    "parent_id": "cat_profile",
                    "display_order": 29,
                    "children": []
                },
                {
                    "id": "83454408-da31-4eb9-8856-6cd4bf93f758",
                    "name": "manage_theme",
                    "display_name": "Theme",
                    "url_pattern": "/api/v1/profile/theme",
                    "route": "/profile/theme",
                    "icon": "Palette",
                    "parent_id": "cat_profile",
                    "display_order": 30,
                    "children": []
                }
            ]
        }
    ]
}