#!/usr/bin/env python3
"""Script to fix duplicate role-menu mappings."""

import sys
sys.path.insert(0, '.')
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from config import settings

engine = create_engine(settings.database_url)
Session = sessionmaker(bind=engine)
session = Session()

# Remove duplicates using a different approach - get valid IDs first
result = session.execute(text('''
    SELECT array_agg(id ORDER BY created_at) as ids, workspace_role_id, menu_item_id
    FROM role_menu_item_mapping 
    GROUP BY workspace_role_id, menu_item_id
    HAVING COUNT(*) > 1
'''))
duplicates = result.fetchall()
print(f'Found {len(duplicates)} duplicate groups')

total_removed = 0
for row in duplicates:
    ids = row[0]
    # Keep the first, delete the rest
    delete_ids = ids[1:]
    if delete_ids:
        placeholders = ','.join([f"'{id}'" for id in delete_ids])
        result = session.execute(text(f'''
            DELETE FROM role_menu_item_mapping 
            WHERE id IN ({placeholders})
        '''))
        total_removed += result.rowcount
        print(f'  Removed {len(delete_ids)} duplicates')

session.commit()
print(f'Total removed: {total_removed}')

# Verify
result = session.execute(text('SELECT COUNT(*) FROM role_menu_item_mapping'))
total = result.scalar()
print(f'Total mappings after cleanup: {total}')

session.close()
print('Cleanup complete!')
