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

# Check the latest agent created
cursor.execute("""
    SELECT id, name, engine_type, created_at
    FROM agents 
    ORDER BY created_at DESC 
    LIMIT 1
""")
agent = cursor.fetchone()

if agent:
    agent_id, name, engine_type, created_at = agent
    print(f"Latest agent:")
    print(f"  ID: {agent_id}")
    print(f"  Name: {name}")
    print(f"  Engine Type: {engine_type}")
    print(f"  Created: {created_at}")
    
    if engine_type == 'domain':
        print("✅ SUCCESS: Agent created with domain engine!")
    else:
        print(f"❌ ISSUE: Agent created with {engine_type} engine instead of domain")
else:
    print("No agents found")

cursor.close()
conn.close()