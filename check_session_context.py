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

# Check if there are any existing agent sessions and their context
cursor.execute("""
    SELECT id, context 
    FROM agent_sessions 
    LIMIT 3
""")
sessions = cursor.fetchall()

print("=== Sample agent_sessions context ===")
for session in sessions:
    session_id, context = session
    print(f"Session ID: {session_id}")
    if context:
        print("Context:")
        print(json.dumps(context, indent=2))
    else:
        print("Context: None")
    print("-" * 50)

cursor.close()
conn.close()