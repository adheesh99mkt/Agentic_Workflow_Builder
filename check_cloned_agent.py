import psycopg2
import json

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()

# Check the latest agent created from template cloning
cursor.execute("""
    SELECT id, name, engine_type, workflow_definition 
    FROM agents 
    WHERE name LIKE '%Data Analysis Agent%' 
    ORDER BY created_at DESC 
    LIMIT 1
""")
agent = cursor.fetchone()

if agent:
    agent_id, name, engine_type, workflow_def = agent
    print(f"Latest template-cloned agent:")
    print(f"  ID: {agent_id}")
    print(f"  Name: {name}")
    print(f"  Engine Type: {engine_type}")
    print(f"  Workflow Definition: {json.dumps(workflow_def, indent=2) if workflow_def else 'None'}")
else:
    print("No template-cloned agent found")

cursor.close()
conn.close()