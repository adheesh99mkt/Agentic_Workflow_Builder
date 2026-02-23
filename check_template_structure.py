import json

with open('backend/templates/agent_templates.json') as f:
    data = json.load(f)

template = next(t for t in data if t['id'] == 'data-analysis-basic')
print('Template structure:')
print(json.dumps(template, indent=2))