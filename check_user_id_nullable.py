import psycopg2

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()
cursor.execute("""
    SELECT column_name, is_nullable 
    FROM information_schema.columns 
    WHERE table_name = 'agent_executions' AND column_name = 'user_id'
""")
result = cursor.fetchone()
print(f'user_id column: {result}')

cursor.close()
conn.close()