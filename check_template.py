import json

# Check if the template exists
with open('backend/templates/agent_templates.json') as f:
    data = json.load(f)

templates = [t for t in data if t['id'] == 'data-analysis-basic']
print('Template found:' if templates else 'Template NOT found')
if templates:
    print(f"Template name: {templates[0]['name']}")
    print(f"Template category: {templates[0]['category']}")
else:
    print('Template does not exist in the file')