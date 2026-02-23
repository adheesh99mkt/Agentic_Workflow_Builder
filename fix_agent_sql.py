"""
Fix agent SQL: check actual enum values and update agent's workflow_definition
"""
import psycopg2
import json
import re
from cryptography.fernet import Fernet
import os, base64

AGENT_ID = "25602c26-27d7-4d87-a6c9-e77b6dd543ef"

# ── App DB connection ─────────────────────────────────────────────────────────
conn = psycopg2.connect(
    host='localhost',
    port=5432,
    database='ai_platform',
    user='platform_admin',
    password='changeme123'
)
cursor = conn.cursor()

# ── 2a. Get the agent's workspace and its db_config ──────────────────────────
print("=== Getting workspace db_config ===")
cursor.execute(
    """
    SELECT w.db_config
    FROM agents a
    JOIN workspaces w ON w.id = a.workspace_id
    WHERE a.id = %s
    """,
    (AGENT_ID,)
)
row = cursor.fetchone()
if not row:
    print("Agent or workspace not found!")
    cursor.close(); conn.close(); exit(1)

raw_db_config = row[0]
if isinstance(raw_db_config, str):
    raw_db_config = json.loads(raw_db_config)
print("Raw db_config keys:", list(raw_db_config.keys()))

# Try to decrypt password (Fernet-encrypted) if needed
def decrypt_if_needed(value: str) -> str:
    """Attempt Fernet decryption; return original if not encrypted."""
    # Load encryption key from env or .env file
    key = os.environ.get("ENCRYPTION_KEY", "")
    if not key:
        # Try reading from .env
        try:
            with open(".env") as f:
                for line in f:
                    if line.startswith("ENCRYPTION_KEY="):
                        key = line.strip().split("=", 1)[1].strip().strip('"\'')
                        break
        except Exception:
            pass
    if key and isinstance(value, str) and len(value) > 30:
        try:
            f = Fernet(key.encode() if isinstance(key, str) else key)
            return f.decrypt(value.encode()).decode()
        except Exception:
            pass
    return value

db_host = raw_db_config.get("host", "localhost")
db_port = int(raw_db_config.get("port", 5432))
db_name = raw_db_config.get("database", "")
db_user = raw_db_config.get("username", raw_db_config.get("user", ""))
db_pass = raw_db_config.get("password", "")
db_pass = decrypt_if_needed(db_pass)

print(f"Customer DB: {db_user}@{db_host}:{db_port}/{db_name}")

# ── 1. Check actual enum values in the CUSTOMER DB ───────────────────────────
print("\n=== payment_status_enum values (customer DB) ===")
try:
    cust_conn = psycopg2.connect(
        host=db_host, port=db_port, database=db_name,
        user=db_user, password=db_pass,
        connect_timeout=10
    )
    cust_cursor = cust_conn.cursor()

    # List ALL enum types first
    cust_cursor.execute("""
        SELECT t.typname, array_agg(e.enumlabel ORDER BY e.enumsortorder)
        FROM pg_type t
        JOIN pg_enum e ON t.oid = e.enumtypid
        GROUP BY t.typname
        ORDER BY t.typname
    """)
    all_enums = cust_cursor.fetchall()
    print("All enum types in customer DB:")
    for ename, evals in all_enums:
        print(f"  {ename}: {evals}")

    # Specifically get payment_status_enum if it exists
    enum_values = []
    for ename, evals in all_enums:
        if 'payment_status' in ename.lower() or 'status' in ename.lower():
            enum_values = evals
            print(f"\nTarget enum '{ename}' values: {evals}")

    cust_cursor.close()
    cust_conn.close()
except Exception as e:
    print(f"Could not connect to customer DB: {e}")
    enum_values = []

# ── 2. Show the agent's current SQL ─────────────────────────────────────────
print("\n=== Agent workflow_definition ===")
cursor.execute(
    "SELECT name, engine_type, workflow_definition FROM agents WHERE id = %s",
    (AGENT_ID,)
)
row = cursor.fetchone()
if not row:
    print(f"Agent {AGENT_ID} not found!")
    cursor.close()
    conn.close()
    exit(1)

name, engine_type, workflow_def = row
print(f"Agent: {name}  |  Engine: {engine_type}")

if isinstance(workflow_def, str):
    workflow_def = json.loads(workflow_def)

sql_query = workflow_def.get("sql_query", "")
print(f"\nCurrent SQL:\n{sql_query}")

# ── 3. Fix the SQL ──────────────────────────────────────────────────────────
fixed_sql = sql_query

# Find all quoted string literals that look like status values
# Replace 'OVERDUE' (any case) with the correct enum value
# Strategy: if the query filters by 'OVERDUE' but enum doesn't have it,
# remove the WHERE condition for status entirely OR replace with a valid value.

# Check if 'overdue' (case-insensitive) appears in the SQL
overdue_pattern = re.compile(r"'OVERDUE'", re.IGNORECASE)
if overdue_pattern.search(fixed_sql):
    print("\n'OVERDUE' found in SQL. Enum values:", enum_values)

    # Option A: Remove the status filter entirely
    # Remove WHERE status = 'OVERDUE' or AND status = 'OVERDUE' patterns
    fixed_sql = re.sub(
        r"\s+AND\s+\w+\.?status\s*=\s*'OVERDUE'",
        "",
        fixed_sql,
        flags=re.IGNORECASE
    )
    fixed_sql = re.sub(
        r"\s+WHERE\s+\w+\.?status\s*=\s*'OVERDUE'",
        "",
        fixed_sql,
        flags=re.IGNORECASE
    )
    # Also handle status IN ('OVERDUE')
    fixed_sql = re.sub(
        r"\s+AND\s+\w+\.?status\s+IN\s*\(\s*'OVERDUE'\s*\)",
        "",
        fixed_sql,
        flags=re.IGNORECASE
    )
    fixed_sql = re.sub(
        r"\s+WHERE\s+\w+\.?status\s+IN\s*\(\s*'OVERDUE'\s*\)",
        "",
        fixed_sql,
        flags=re.IGNORECASE
    )
    print(f"\nFixed SQL (removed OVERDUE filter):\n{fixed_sql}")
else:
    print("\nNo 'OVERDUE' literal found in SQL — checking for other patterns...")
    # Show all quoted strings in the SQL for inspection
    literals = re.findall(r"'[^']+'", sql_query)
    print("String literals in SQL:", literals)

print("\n=== Fixing SQL with JSONB casts ===")

# The LLM is hallucinating WHERE status='OVERDUE' when fixing JSONB errors.
# Fix: apply proper JSONB casts to the original SQL so LLM correction never runs.
FIXED_SQL = """SELECT
    DATE_TRUNC('month', (icap_invoice.invoice_date #>> '{}')::timestamp) AS month,
    icap_vendor.name AS vendor_name,
    COUNT(icap_invoice.id) AS total_invoices,
    SUM((icap_invoice.total #>> '{}')::numeric) AS total_amount,
    AVG(DATE_PART('day',
        (icap_invoice.due_date #>> '{}')::timestamp
        - (icap_invoice.invoice_date #>> '{}')::timestamp
    )) AS average_payment_delay
FROM
    icap_invoice
JOIN
    icap_vendor ON icap_invoice.vendor_id = icap_vendor.id
JOIN
    icap_document ON icap_invoice.document_id = icap_document.id
WHERE
    icap_vendor.active = true
GROUP BY
    1, 2
ORDER BY
    1, 2"""

print(f"Fixed SQL:\n{FIXED_SQL}")

print("\n=== Updating agent workflow_definition ===")
workflow_def["sql_query"] = FIXED_SQL
cursor.execute(
    "UPDATE agents SET workflow_definition = %s WHERE id = %s",
    (json.dumps(workflow_def), AGENT_ID)
)
conn.commit()
print("Agent SQL updated successfully!")

cursor.close()
conn.close()
