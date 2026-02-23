import psycopg2

conn = psycopg2.connect(
    host='localhost', 
    port=5432, 
    database='ai_platform', 
    user='platform_admin', 
    password='changeme123'
)

cursor = conn.cursor()
cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE '%message%'")
tables = cursor.fetchall()
print('Message-related tables:', tables)

cursor.close()
conn.close()