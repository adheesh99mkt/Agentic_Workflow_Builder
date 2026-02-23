import json

with open('backend/templates/agent_templates.json') as f:
    data = json.load(f)

print('Templates and their engine types:')
for template in data:
    print(f'  {template["id"]}: {template["engine_type"]}')