import psycopg2

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()
cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
tables = cursor.fetchall()
print('All tables in database:')
for table in tables:
    print(f"  - {table[0]}")

cursor.close()
conn.close()