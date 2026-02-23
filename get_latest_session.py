import psycopg2

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()

# Get the latest draft agent and its session
cursor.execute("""
    SELECT s.id as session_id, a.id as agent_id, a.name 
    FROM agent_sessions s 
    JOIN agents a ON s.agent_id = a.id 
    WHERE a.status = 'draft' 
    ORDER BY s.created_at DESC 
    LIMIT 1
""")

result = cursor.fetchone()
if result:
    session_id, agent_id, agent_name = result
    print(f"Session ID: {session_id}")
    print(f"Agent ID: {agent_id}")
    print(f"Agent Name: {agent_name}")
else:
    print("No draft agents with sessions found")

cursor.close()
conn.close()