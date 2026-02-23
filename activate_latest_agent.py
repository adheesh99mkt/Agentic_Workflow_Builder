import psycopg2

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()

# Activate the latest draft agent
cursor.execute("""
    UPDATE agents 
    SET status = 'active' 
    WHERE id = (
        SELECT a.id 
        FROM agents a
        JOIN users u ON a.created_by = u.id
        WHERE a.status = 'draft' 
        AND u.email = 'alice.smith@test.com'
        ORDER BY a.created_at DESC 
        LIMIT 1
    )
    RETURNING id, name, status
""")

result = cursor.fetchone()
if result:
    agent_id, name, new_status = result
    print(f"✅ Activated agent: {name}")
    print(f"Agent ID: {agent_id}")
    print(f"New Status: {new_status}")
else:
    print("❌ No draft agents found for this user")

conn.commit()
cursor.close()
conn.close()