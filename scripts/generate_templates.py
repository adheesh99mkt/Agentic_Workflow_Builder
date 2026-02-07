import json
import uuid

industries = [
    "Retail", "Fintech", "SaaS", "Healthcare", "Manufacturing", 
    "Logistics", "Education", "Real Estate", "Insurance", "Hospitality", "Enterprise"
]

templates = []

for industry in industries:
    for i in range(1, 6):
        template_id = f"{industry.lower()}_report_{i}"
        name = f"{industry} {['Summary', 'Audit', 'Performance', 'Growth', 'Risk'][i-1]} Report"
        
        template = {
            "id": template_id,
            "name": name,
            "description": f"Standard {name.lower()} for the {industry} industry.",
            "engine_type": "report",
            "category": industry.lower(),
            "organization_type": industry,
            "tags": [industry.lower(), "standard", "automated"],
            "workflow_template": {
                "intent": {
                    "objective": f"Analyze {name.lower()} data for {industry}",
                    "entities": ["transactions", "customers", "products"],
                    "aggregations": ["SUM", "COUNT"],
                    "time_range": "last_30_days"
                },
                "explanation": f"This template helps {industry} businesses understand their {name.lower()} metrics.",
                "chart_suggestions": [
                    {"type": "bar", "title": f"{industry} Metrics"},
                    {"type": "line", "title": "Trend Analysis"}
                ]
            },
            "required_tables": ["transactions"],
            "required_columns": ["amount", "date", "status"]
        }
        templates.append(template)

with open('backend/templates/organization_templates.json', 'w') as f:
    json.dump(templates, f, indent=4)

print(f"Generated {len(templates)} templates.")
