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

# Check the latest agents
cursor.execute("""
    SELECT id, name, engine_type, created_at
    FROM agents 
    ORDER BY created_at DESC 
    LIMIT 5
""")
agents = cursor.fetchall()

print("Latest 5 agents:")
for agent in agents:
    agent_id, name, engine_type, created_at = agent
    print(f"  {created_at}: {name} (ID: {agent_id}) - Engine: {engine_type}")

cursor.close()
conn.close()