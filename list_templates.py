import json

# Load templates
templates = json.load(open('backend/templates/agent_templates.json'))

print("Available templates:")
for template in templates:
    print(f"  {template['id']}: {template['name']} (Type: {template['engine_type']})")

print("\nAnalysis templates:")
for template in templates:
    if template['engine_type'] == 'analysis':
        print(f"  {template['id']}: {template['name']}")