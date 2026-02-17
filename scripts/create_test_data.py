"""
Create Test Data for AI Platform
Creates a test workspace database with sample data (5+ rows per table)
"""

import psycopg2
from psycopg2.extras import Json
import random
from datetime import datetime, timedelta

# Database connection settings
DB_HOST = "localhost"
DB_PORT = 5432
DB_ADMIN_USER = "platform_admin"
DB_ADMIN_PASSWORD = "changeme123"

# Test workspace database settings
WORKSPACE_DB_NAME = "demo_workspace_db"
WORKSPACE_DB_USER = "demo_user"
WORKSPACE_DB_PASSWORD = "demo_password"


def create_workspace_database():
    """Create a new database for the test workspace"""
    print("🗄️  Creating workspace database...")
    
    # Connect to PostgreSQL as admin
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_ADMIN_USER,
        password=DB_ADMIN_PASSWORD,
        database="postgres"
    )
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Drop database if exists
    cursor.execute(f"DROP DATABASE IF EXISTS {WORKSPACE_DB_NAME}")
    
    # Create database
    cursor.execute(f"CREATE DATABASE {WORKSPACE_DB_NAME}")
    print(f"✅ Database '{WORKSPACE_DB_NAME}' created")
    
    # Create user
    cursor.execute(f"DROP USER IF EXISTS {WORKSPACE_DB_USER}")
    cursor.execute(f"CREATE USER {WORKSPACE_DB_USER} WITH PASSWORD '{WORKSPACE_DB_PASSWORD}'")
    cursor.execute(f"GRANT CONNECT ON DATABASE {WORKSPACE_DB_NAME} TO {WORKSPACE_DB_USER}")
    print(f"✅ User '{WORKSPACE_DB_USER}' created")
    
    cursor.close()
    conn.close()


def create_schema_and_data():
    """Create tables and insert sample data"""
    print("\n📊 Creating schema and inserting data...")
    
    # Connect to workspace database
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_ADMIN_USER,
        password=DB_ADMIN_PASSWORD,
        database=WORKSPACE_DB_NAME
    )
    cursor = conn.cursor()
    
    # Create customers table
    print("\n📋 Creating 'customers' table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id SERIAL PRIMARY KEY,
            customer_name VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            phone VARCHAR(20),
            address JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Insert 10 customers with realistic data
    customers_data = [
        ("John Smith", "john.smith@email.com", "555-0101", {"street": "123 Main St", "city": "New York", "state": "NY", "zip": "10001", "country": "USA"}),
        ("Sarah Johnson", "sarah.j@email.com", "555-0102", {"street": "456 Oak Ave", "city": "Los Angeles", "state": "CA", "zip": "90001", "country": "USA"}),
        ("Michael Brown", "m.brown@email.com", "555-0103", {"street": "789 Pine Rd", "city": "Chicago", "state": "IL", "zip": "60601", "country": "USA"}),
        ("Emily Davis", "emily.d@email.com", "555-0104", {"street": "321 Elm St", "city": "Houston", "state": "TX", "zip": "77001", "country": "USA"}),
        ("David Wilson", "d.wilson@email.com", "555-0105", {"street": "654 Maple Dr", "city": "Phoenix", "state": "AZ", "zip": "85001", "country": "USA"}),
        ("Jessica Martinez", "jessica.m@email.com", "555-0106", {"street": "987 Cedar Ln", "city": "Philadelphia", "state": "PA", "zip": "19101", "country": "USA"}),
        ("James Anderson", "j.anderson@email.com", "555-0107", {"street": "147 Birch Way", "city": "San Antonio", "state": "TX", "zip": "78201", "country": "USA"}),
        ("Jennifer Taylor", "jen.taylor@email.com", "555-0108", {"street": "258 Spruce Ct", "city": "San Diego", "state": "CA", "zip": "92101", "country": "USA"}),
        ("Robert Thomas", "r.thomas@email.com", "555-0109", {"street": "369 Ash Blvd", "city": "Dallas", "state": "TX", "zip": "75201", "country": "USA"}),
        ("Linda Garcia", "linda.g@email.com", "555-0110", {"street": "741 Willow Pl", "city": "San Jose", "state": "CA", "zip": "95101", "country": "USA"})
    ]
    
    customers = []
    for name, email, phone, address in customers_data:
        cursor.execute("""
            INSERT INTO customers (customer_name, email, phone, address)
            VALUES (%s, %s, %s, %s)
            RETURNING customer_id
        """, (name, email, phone, Json(address)))
        customer_id = cursor.fetchone()[0]
        customers.append(customer_id)
    
    print(f"✅ Inserted {len(customers)} customers")
    
    # Create orders table
    print("\n📋 Creating 'orders' table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id SERIAL PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
            order_date DATE NOT NULL,
            total_amount DECIMAL(10, 2) NOT NULL,
            status VARCHAR(50) NOT NULL,
            metadata JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Insert 20 orders
    orders = []
    statuses = ['pending', 'completed', 'cancelled', 'shipped', 'delivered']
    payment_methods = ['credit_card', 'debit_card', 'paypal', 'bank_transfer']
    shipping_methods = ['standard', 'express', 'overnight']
    
    base_date = datetime.now()
    for i in range(20):
        customer_id = random.choice(customers)
        days_ago = random.randint(1, 90)
        order_date = (base_date - timedelta(days=days_ago)).date()
        total_amount = round(random.uniform(50, 5000), 2)
        status = random.choice(statuses)
        metadata = {
            "payment_method": random.choice(payment_methods),
            "shipping_method": random.choice(shipping_methods),
            "notes": f"Order note {i+1}"
        }
        
        cursor.execute("""
            INSERT INTO orders (customer_id, order_date, total_amount, status, metadata)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING order_id
        """, (customer_id, order_date, total_amount, status, Json(metadata)))
        
        order_id = cursor.fetchone()[0]
        orders.append(order_id)
    
    print(f"✅ Inserted {len(orders)} orders")
    
    # Create order_items table
    print("\n📋 Creating 'order_items' table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            item_id SERIAL PRIMARY KEY,
            order_id INTEGER NOT NULL REFERENCES orders(order_id),
            product_name VARCHAR(255) NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10, 2) NOT NULL,
            subtotal DECIMAL(10, 2) NOT NULL
        )
    """)
    
    # Insert order items
    products = [
        "Laptop", "Mouse", "Keyboard", "Monitor", "Headphones",
        "Webcam", "USB Cable", "HDMI Cable", "Desk Chair", "Standing Desk",
        "Phone", "Tablet", "Charger", "Case", "Screen Protector"
    ]
    
    item_count = 0
    for order_id in orders:
        num_items = random.randint(2, 5)
        for _ in range(num_items):
            product_name = random.choice(products)
            quantity = random.randint(1, 5)
            unit_price = round(random.uniform(10, 500), 2)
            subtotal = round(quantity * unit_price, 2)
            
            cursor.execute("""
                INSERT INTO order_items (order_id, product_name, quantity, unit_price, subtotal)
                VALUES (%s, %s, %s, %s, %s)
            """, (order_id, product_name, quantity, unit_price, subtotal))
            
            item_count += 1
    
    print(f"✅ Inserted {item_count} order items")
    
    # Grant permissions to demo user
    print("\n🔐 Granting permissions to demo user...")
    cursor.execute(f"GRANT SELECT ON ALL TABLES IN SCHEMA public TO {WORKSPACE_DB_USER}")
    cursor.execute(f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {WORKSPACE_DB_USER}")
    
    # Commit changes
    conn.commit()
    cursor.close()
    conn.close()
    
    print("\n✅ Schema and data creation complete!")


def display_summary():
    """Display summary of created data"""
    print("\n" + "="*60)
    print("📊 TEST DATA SUMMARY")
    print("="*60)
    
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=WORKSPACE_DB_USER,
        password=WORKSPACE_DB_PASSWORD,
        database=WORKSPACE_DB_NAME
    )
    cursor = conn.cursor()
    
    # Count records
    cursor.execute("SELECT COUNT(*) FROM customers")
    customer_count = cursor.fetchone()[0]
    print(f"👥 Customers: {customer_count}")
    
    cursor.execute("SELECT COUNT(*) FROM orders")
    order_count = cursor.fetchone()[0]
    print(f"📦 Orders: {order_count}")
    
    cursor.execute("SELECT COUNT(*) FROM order_items")
    item_count = cursor.fetchone()[0]
    print(f"📋 Order Items: {item_count}")
    
    # Show samples
    print("\n" + "-"*60)
    print("Sample Customers:")
    print("-"*60)
    cursor.execute("SELECT customer_id, customer_name, email FROM customers LIMIT 3")
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Name: {row[1]}, Email: {row[2]}")
    
    print("\n" + "-"*60)
    print("Sample Orders:")
    print("-"*60)
    cursor.execute("""
        SELECT o.order_id, c.customer_name, o.order_date, o.total_amount, o.status
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        LIMIT 3
    """)
    for row in cursor.fetchall():
        print(f"  Order #{row[0]}, Customer: {row[1]}, Date: {row[2]}, Amount: ${row[3]}, Status: {row[4]}")
    
    cursor.close()
    conn.close()
    
    print("\n" + "="*60)
    print("✅ Test database ready!")
    print("="*60)
    print(f"\n📝 Connection Details:")
    print(f"   Host: {DB_HOST}")
    print(f"   Port: {DB_PORT}")
    print(f"   Database: {WORKSPACE_DB_NAME}")
    print(f"   Username: {WORKSPACE_DB_USER}")
    print(f"   Password: {WORKSPACE_DB_PASSWORD}")


if __name__ == "__main__":
    try:
        print("🚀 Starting test data creation...\n")
        create_workspace_database()
        create_schema_and_data()
        display_summary()
        print("\n🎉 Done! Next: Run setup_keycloak.py, then test_api.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
