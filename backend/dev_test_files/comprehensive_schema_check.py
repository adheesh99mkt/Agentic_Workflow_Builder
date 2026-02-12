"""
Comprehensive schema check - find ALL missing columns across ALL tables.
"""

import asyncio
import asyncpg
from config import settings
from urllib.parse import urlparse
from models import Base
from sqlalchemy import inspect


async def check_all_tables():
    """Compare SQLAlchemy models with actual database schema."""

    # Parse DATABASE_URL
    db_url = settings.database_url.replace("postgresql+asyncpg://", "postgresql://")
    parsed = urlparse(db_url)

    conn = await asyncpg.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        user=parsed.username,
        password=parsed.password,
        database=parsed.path.lstrip('/')
    )

    try:
        print("=" * 80)
        print("COMPREHENSIVE SCHEMA CHECK - All 35 Tables")
        print("=" * 80)

        all_issues = []
        tables_checked = 0

        # Get all tables from SQLAlchemy models
        for table_name in sorted(Base.metadata.tables.keys()):
            tables_checked += 1
            table = Base.metadata.tables[table_name]

            # Get actual columns from database
            try:
                db_columns = await conn.fetch(f"""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                    AND table_name = '{table_name}'
                    ORDER BY ordinal_position;
                """)

                db_column_names = {row['column_name'] for row in db_columns}

                # Get expected columns from SQLAlchemy model
                model_columns = {col.name for col in table.columns}

                # Find missing columns
                missing = model_columns - db_column_names

                if missing:
                    print(f"\n[ISSUE] Table: {table_name}")
                    print(f"  Missing columns: {', '.join(sorted(missing))}")
                    all_issues.append({
                        'table': table_name,
                        'missing_columns': sorted(missing)
                    })

                    # Show column details from model
                    for col_name in sorted(missing):
                        col = table.columns[col_name]
                        nullable = "NULL" if col.nullable else "NOT NULL"
                        default = f" DEFAULT {col.server_default}" if col.server_default else ""
                        print(f"    - {col_name}: {col.type} {nullable}{default}")

            except Exception as e:
                print(f"\n[ERROR] Table {table_name}: {e}")
                all_issues.append({
                    'table': table_name,
                    'error': str(e)
                })

        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Tables checked: {tables_checked}")
        print(f"Tables with issues: {len(all_issues)}")

        if not all_issues:
            print("\n[SUCCESS] All tables match! No missing columns found.")
        else:
            print(f"\n[WARNING] Found {len(all_issues)} tables with missing columns:")
            for issue in all_issues:
                if 'missing_columns' in issue:
                    print(f"  - {issue['table']}: {len(issue['missing_columns'])} missing columns")

        print("=" * 80)

        return all_issues

    finally:
        await conn.close()


if __name__ == "__main__":
    issues = asyncio.run(check_all_tables())

    if issues:
        print("\n" + "=" * 80)
        print("RECOMMENDATION: Create a migration script to add missing columns")
        print("=" * 80)
