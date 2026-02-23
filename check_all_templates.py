import json
import glob

print("🔍 Checking Template Files")
print("=" * 30)

files = glob.glob('backend/templates/*_templates.json')
total_templates = 0

for file_path in files:
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        template_count = len(data)
        print(f"{file_path}: {template_count} templates")
        total_templates += template_count
        
        # Show sample templates
        if data:
            print(f"  Sample templates:")
            for i, template in enumerate(data[:2]):  # Show first 2
                print(f"    {i+1}. {template.get('id', 'N/A')}: {template.get('name', 'N/A')}")
            if len(data) > 2:
                print(f"    ... and {len(data) - 2} more")
        print()
        
    except Exception as e:
        print(f"{file_path}: Error reading file - {e}")

print(f"Total templates across all files: {total_templates}")

# Check specifically for the problematic template
print(f"\n🔍 Looking for 'data-analysis-basic':")
for file_path in files:
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        matches = [t for t in data if t.get('id') == 'data-analysis-basic']
        if matches:
            print(f"✅ Found in {file_path}")
            template = matches[0]
            print(f"   Name: {template.get('name')}")
            print(f"   Category: {template.get('category')}")
            print(f"   Engine Type: {template.get('engine_type')}")
    except Exception as e:
        continue