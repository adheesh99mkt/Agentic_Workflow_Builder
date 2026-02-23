import json

# Load templates
templates = json.load(open('backend/templates/agent_templates.json'))

# Find analysis templates
analysis_templates = [t for t in templates if t['engine_type'] == 'analysis']

print(f"Found {len(analysis_templates)} analysis templates:")
for template in analysis_templates:
    print(f"  {template['id']}: {template['name']}")