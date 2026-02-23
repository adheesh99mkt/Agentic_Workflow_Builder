import json

# Test the template loading function
def load_templates(template_type: str = "agent"):
    """Load agent templates from JSON file"""
    filename = "agent_templates.json" if template_type == "agent" else "organization_templates.json"
    template_file = f"backend/templates/{filename}"
    
    try:
        with open(template_file, 'r') as f:
            templates = json.load(f)
        print(f"Loaded {len(templates)} {template_type} templates")
        return templates
    except FileNotFoundError:
        print(f"{template_type} templates file not found")
        return []
    except json.JSONDecodeError as e:
        print(f"Failed to parse {template_type} templates: {e}")
        return []

# Test loading templates
templates = load_templates("agent")
print(f"Total templates loaded: {len(templates)}")

# Check if our new template is there
data_analysis_template = next((t for t in templates if t.get("id") == "data-analysis-basic"), None)
if data_analysis_template:
    print("✅ data-analysis-basic template found!")
    print(f"  Name: {data_analysis_template['name']}")
    print(f"  Engine type: {data_analysis_template['engine_type']}")
else:
    print("❌ data-analysis-basic template NOT found!")