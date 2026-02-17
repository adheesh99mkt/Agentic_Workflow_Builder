/api/v1/users/me
the dynamic response i expecting
{
    "id": "4fd9899c-6995-43e4-890d-3aef934adfe8",
    "workspace_id": "f6eb5f0d-9125-4e8a-a56a-02f49231f075",
    "email": "meropeg264@desiys.com",
    "role": "consumer_admin",
    "workspace_role": {
        "id": "d04c5c95-45c8-46f4-bf59-f1bcaec4158d",
        "master_role_id": "00000000-0000-0000-0000-000000000002",
        "master_role_name": "consumer_admin",
        "is_system_role": true,
        "custom_role_name": null,
        "custom_role_description": null
    },
    "is_active": true,
    "email_verified": false,
    "created_at": "2026-02-14T22:29:06.151328+00:00",
    "menu_items": [
        {
            "id": "uuid of home menu",
            "name": "view_home",
			"display_name": "Home",
			"url_pattern": null,
			"route": "/home",
			"icon": "Home",
			"parent_id": null,
			"display_order": 1,
            "children": [
                {
                    "id": "01995ff5-49af-49d1-80a9-6ffd8b9d85c1",
                    "name": "view_dashboard",
                    "display_name": "Dashboard",
                    "url_pattern": "/api/v1/dashboard",
                    "route": "/dashboard",
                    "icon": "LayoutDashboard",
                    "parent_id": "uuid of home menu",
                    "display_order": 2,
                    "children": []
                }
            ]
        },
        {
           "id": "9164b3ab-a7be-46c1-bcf7-0f076b0f3d6e",
			"name": "view_studio",
			"display_name": "Studio",
			"url_pattern": null,
			"route": "/studio",
			"icon": "BotIcon",
			"parent_id": null,
			"display_order": 3,
            "children": [
                {
                    "id": "53a57289-2a9c-4617-bb87-259196518040",
                    "name": "view_agents",
                    "display_name": "Agents",
                    "url_pattern": "/api/v1/agents",
                    "route": "/studio/agents",
                    "icon": "BotIcon",
                    "parent_id": "9164b3ab-a7be-46c1-bcf7-0f076b0f3d6e",
                    "display_order": 4,
                    "children": 
					[
						{
							"id": "uuid of my agents menu",
							"name": "view_agents",
							"display_name": "My Agents",
							"url_pattern": "/api/v1/agents",
							"route": "/studio/agents/my_agents",
							"icon": "Brain",
							"parent_id": "53a57289-2a9c-4617-bb87-259196518040",
							"display_order": 5,
							"children": []
						},
						{
							"id": "uuid of create agents menu",
							"name": "create_agents",
							"display_name": "Create Agents",
							"url_pattern": "/api/v1/templates",
							"route": "/studio/agents/create_agents",
							"icon": "GitBranchPlus",
							"parent_id": "53a57289-2a9c-4617-bb87-259196518040",
							"display_order": 6,
							"children": []
						},
						{
							"id": "uuid of session history menu",
							"name": "view_sessions",
							"display_name": "Session History",
							"url_pattern": "/api/v1/sessions",
							"route": "/studio/agents/sessions",
							"icon": "History ",
							"parent_id": "53a57289-2a9c-4617-bb87-259196518040",
							"display_order": 7,
							"children": []
						}
					]
                },
                {
                    "id": "0d2fc1e1-1e09-44e0-a29d-09ef30b36983",
                    "name": "view_templates",
                    "display_name": "Templates",
                    "url_pattern": "/api/v1/templates",
                    "route": "/studio/templates",
                    "icon": "TemplateIcon",
                    "parent_id": "9164b3ab-a7be-46c1-bcf7-0f076b0f3d6e",
                    "display_order": 8,
                    "children": []
                }
            ]
        },
        {
            "id": "d1fa6d53-f9f4-4bfd-abc2-a23f112118e4",
			"name": "view_developer",
			"display_name": "Developer",
			"url_pattern": "/api/v1/developer",
			"route": "/developer",
			"icon": "Server",
			"parent_id": null,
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
        },
        {
            "id": "uuid of adminsitration menu",
			"name": "view_administration",
			"display_name": "Administration",
			"url_pattern": "/api/v1/administration",
			"route": "/administration",
			"icon": "Building2",
			"parent_id": null,
            "display_order": 13,
            "children": [
                {
                    "id": "5ad823b3-cbca-4a1e-859a-ff1d8d837e38",
                    "name": "view_administration",
                    "display_name": "Administration",
                    "url_pattern": "/api/v1/administration",
                    "route": "/administration",
                    "icon": "Building2",
                    "parent_id": "uuid of adminsitration menu",
                    "display_order": 14,
                    "children": []
                },
                {
                    "id": "8c6058e4-2aec-4938-9d44-4d927285f77d",
                    "name": "view_workspaces",
                    "display_name": "Workspaces",
                    "url_pattern": "/api/v1/administration/workspaces",
                    "route": "/administration/workspaces",
                    "icon": "BuildingIcon",
                    "parent_id": "uuid of adminsitration menu",
                    "display_order": 15,
                    "children": []
                },
                {
                    "id": "30a3f816-c0eb-4d4a-b220-f74fa47d0abc",
                    "name": "view_users",
                    "display_name": "Users",
                    "url_pattern": "/api/v1/administration/users",
                    "route": "/administration/users",
                    "icon": "UserIcon",
                    "parent_id": "uuid of adminsitration menu",
                    "display_order": 16,
                    "children": []
                }
            ]
        },
        {
            "id": "uuid of settings menu",
			"name": "view_manage_settings",
			"display_name": "Settings",
			"url_pattern": "/api/v1/settings",
			"route": "/settings",
			"icon": "Settings ",
			"parent_id": null,
			"display_order": 17,
            "children": [
                {
                    "id": "65b73fd7-6211-43c9-9f38-c80d9c5ebbfb",
                    "name": "view_profile",
                    "display_name": "View Profile",
                    "url_pattern": "/api/v1/profile/view",
                    "route": "/profile/view",
                    "icon": "UserIcon",
                    "parent_id": "uuid of settings menu",
                    "display_order": 18,
                    "children": []
                },
                {
                    "id": "83454408-da31-4eb9-8856-6cd4bf93f758",
                    "name": "manage_theme",
                    "display_name": "Theme",
                    "url_pattern": "/api/v1/profile/theme",
                    "route": "/profile/theme",
                    "icon": "Palette",
                    "parent_id": "uuid of settings menu",
                    "display_order": 19,
                    "children": []
                }
            ]
        }
    ]
}