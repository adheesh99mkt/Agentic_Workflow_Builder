import psycopg2

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()
cursor.execute("SELECT id FROM workspaces WHERE id::text = 'public-workspace'")
result = cursor.fetchone()
print(f'Workspace exists: {result is not None}')

cursor.close()
conn.close()