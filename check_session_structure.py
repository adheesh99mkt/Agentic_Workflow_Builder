import psycopg2

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()

# Check agent_sessions table structure
print("=== agent_sessions table structure ===")
cursor.execute("""
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'agent_sessions' 
    ORDER BY ordinal_position
""")
columns = cursor.fetchall()
for column in columns:
    print(f"  {column[0]}: {column[1]}")

print("\n=== prompt_logs table structure ===")
cursor.execute("""
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'prompt_logs' 
    ORDER BY ordinal_position
""")
columns = cursor.fetchall()
for column in columns:
    print(f"  {column[0]}: {column[1]}")

cursor.close()
conn.close()