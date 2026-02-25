"""
Database Introspection Service
Automatically pulls schema metadata for PostgreSQL databases
"""

import asyncpg
import logging
from typing import Dict, Any, List
from backend.adapters.base import DBReaderConfig

logger = logging.getLogger(__name__)

class IntrospectionError(Exception):
    """Raised when introspection fails"""
    pass

class IntrospectionService:
    """
    Introspects a database to extract tables, columns, and relationships
    """
    
    def __init__(self):
        self.table_query = """
    SELECT 
        table_name, 
        obj_description((quote_ident(table_schema) || '.' || quote_ident(table_name))::regclass, 'pg_class') as description
    FROM 
        information_schema.tables 
    WHERE 
        table_schema = 'public' 
        AND table_type = 'BASE TABLE';
    """
        
        self.view_query = """
    SELECT 
        table_name, 
        obj_description((quote_ident(table_schema) || '.' || quote_ident(table_name))::regclass, 'pg_class') as description
    FROM 
        information_schema.views 
    WHERE 
        table_schema = 'public';
    """
        
        self.column_query = """
    SELECT 
        table_name,
        column_name,
        data_type,
        is_nullable,
        column_default,
        (
            SELECT pg_catalog.col_description(c.oid, cols.ordinal_position::int)
            FROM pg_catalog.pg_class c
            WHERE c.oid = (quote_ident(cols.table_schema) || '.' || quote_ident(cols.table_name))::regclass
        ) as description
    FROM 
        information_schema.columns cols
    WHERE 
        table_schema = 'public'
    ORDER BY 
        table_name, ordinal_position;
    """
        
        self.pk_query = """
    SELECT 
        tc.table_name, 
        kcu.column_name
    FROM 
        information_schema.table_constraints AS tc 
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
    WHERE 
        tc.constraint_type = 'PRIMARY KEY' 
        AND tc.table_schema = 'public';
    """
        
        self.fk_query = """
    SELECT
        tc.table_name, 
        kcu.column_name, 
        ccu.table_name AS foreign_table_name,
        ccu.column_name AS foreign_column_name 
    FROM 
        information_schema.table_constraints AS tc 
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
          AND ccu.table_schema = tc.table_schema
    WHERE 
        tc.constraint_type = 'FOREIGN KEY' 
        AND tc.table_schema = 'public';
    """

    async def introspect_postgres(self, config: DBReaderConfig) -> Dict[str, Any]:
        """
        Connect to PostgreSQL and extract schema metadata
        """
        conn = None
        try:
            host = config.host
            port = config.port
            user = config.username
            password = config.password
            database = config.database

            # Safety check: If user pasted a full URL into the host field
            if "://" in host:
                try:
                    from sqlalchemy.engine import make_url
                    url = make_url(host)
                    host = url.host or host
                    port = url.port or port
                    user = url.username or user
                    password = url.password or password
                    database = url.database or database
                    logger.info(f"Parsed connection details from URL in host field. New host: {host}")
                except Exception as e:
                    logger.warn(f"Failed to parse URL from host field: {e}")

            logger.info(f"Introspecting database: {database} on {host}")
            
            # Use SSL if enabled (critical for AWS RDS)
            ssl_value = 'require' if config.ssl_enabled else False
            
            try:
                logger.info(f"Attempting connection to {host}:{port} (SSL: {ssl_value})")
                conn = await asyncpg.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=password,
                    database=database,
                    timeout=30, # Increased timeout to 30s
                    ssl=ssl_value
                )
            except asyncpg.InternalClientError as e:
                logger.error(f"Internal asyncpg error: {type(e).__name__}: {str(e)}")
                raise IntrospectionError(f"Database driver error: {str(e)}")
            except asyncpg.InvalidPasswordError:
                raise IntrospectionError("Database authentication failed: Invalid password")
            except Exception as e:
                error_type = type(e).__name__
                error_msg = str(e)
                logger.error(f"Connection attempt failed: {error_type}: {error_msg}")
                if "timeout" in error_msg.lower() or "timeout" in error_type.lower():
                    raise IntrospectionError(f"Connection timed out after 30s. Ensure your IP is whitelisted in AWS Security Groups for {config.host}")
                raise IntrospectionError(f"Could not connect to {config.host} ({error_type}): {error_msg}")
            
            # 1. Get Tables
            tables_rows = await conn.fetch(self.table_query)
            
            # 2. Get Views
            views_rows = await conn.fetch(self.view_query)
            
            # 3. Get Columns
            columns_rows = await conn.fetch(self.column_query)
            
            # 4. Get PKs
            pk_rows = await conn.fetch(self.pk_query)
            pks = {(row['table_name'], row['column_name']) for row in pk_rows}
            
            # 5. Get FKs
            fk_rows = await conn.fetch(self.fk_query)
            fks = {}
            for row in fk_rows:
                key = (row['table_name'], row['column_name'])
                fks[key] = {
                    "is_fk": True,
                    "target_table": row['foreign_table_name'],
                    "target_column": row['foreign_column_name']
                }

            # 6. Build JSON Structure
            schema_metadata = {"tables": {}, "views": {}}
            
            # Initialize tables
            for t_row in tables_rows:
                t_name = t_row['table_name']
                schema_metadata["tables"][t_name] = {
                    "description": t_row['description'] or "",
                    "columns": {}
                }
            
            # Initialize views
            for v_row in views_rows:
                v_name = v_row['table_name']
                schema_metadata["views"][v_name] = {
                    "description": v_row['description'] or "",
                    "columns": {}
                }
            
            # Populate columns for both tables and views
            for c_row in columns_rows:
                t_name = c_row['table_name']
                
                # Add to tables if it exists
                if t_name in schema_metadata["tables"]:
                    target_section = schema_metadata["tables"]
                # Add to views if it exists
                elif t_name in schema_metadata["views"]:
                    target_section = schema_metadata["views"]
                else:
                    continue
                
                c_name = c_row['column_name']
                is_pk = (t_name, c_name) in pks
                fk_info = fks.get((t_name, c_name), {"is_fk": False, "target_table": None, "target_column": None})
                
                target_section[t_name]["columns"][c_name] = {
                    "type": c_row['data_type'],
                    "nullable": c_row['is_nullable'] == 'YES',
                    "primary_key": is_pk,
                    "foreign_key": fk_info,
                    "description": c_row['description'] or ""
                }
                
            return schema_metadata

        except Exception as e:
            logger.error(f"PostgreSQL introspection failed: {e}")
            raise IntrospectionError(f"Cloud not connect to database or read schema: {str(e)}")
        finally:
            if conn:
                await conn.close()

# Export instance
introspection_service = IntrospectionService()
