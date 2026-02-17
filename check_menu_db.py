import sqlite3

# Connect to the database
conn = sqlite3.connect('app.db')
cursor = conn.cursor()

# Check signup related menu items
print("=== Signup related menu items ===")
cursor.execute('SELECT name, url_pattern FROM menu_items WHERE name LIKE "%signup%" OR url_pattern LIKE "%signup%"')
results = cursor.fetchall()
for row in results:
    print(f"  {row[0]} -> {row[1]}")

# Check onboarding menu items
print("\n=== Onboarding menu items ===")
cursor.execute('SELECT name, url_pattern FROM menu_items WHERE url_pattern LIKE "%onboarding%"')
results = cursor.fetchall()
for row in results:
    print(f"  {row[0]} -> {row[1]}")

# Check all administration menu items
print("\n=== Administration menu items ===")
cursor.execute('SELECT name, url_pattern FROM menu_items WHERE url_pattern LIKE "%administration%"')
results = cursor.fetchall()
for row in results:
    print(f"  {row[0]} -> {row[1]}")

conn.close()