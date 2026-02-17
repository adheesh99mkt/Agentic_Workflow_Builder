"""
Database Adapters Package

This package provides database adapter implementations that enable seamless
integration with different database management systems. Adapters abstract
database-specific operations behind a unified interface.

Adapter Types:
- base.py: Abstract base classes and common adapter interfaces
- mysql.py: MySQL database adapter with connection pooling and query optimization
- postgres.py: PostgreSQL database adapter with advanced features support
- sqlite.py: SQLite adapter for lightweight database operations
- mssql.py: Microsoft SQL Server adapter for enterprise database integration

Core Architecture:
- Adapters implement a standardized interface for database operations
- Base classes define common patterns for connection management and transactions
- Each adapter handles database-specific SQL dialects and features
- Built-in support for connection pooling, retry logic, and error handling
- Transaction management with automatic rollback on failures

Usage Examples:
    from backend.adapters import PostgresAdapter, MySQLAdapter
    
    # Initialize adapters
    postgres_adapter = PostgresAdapter(connection_params)
    mysql_adapter = MySQLAdapter(connection_params)
    
    # Execute queries
    results = await postgres_adapter.execute_query("SELECT * FROM users")
    await mysql_adapter.execute_transaction([
        "INSERT INTO users (name) VALUES ('John')",
        "UPDATE profiles SET status = 'active' WHERE user_id = 1"
    ])
    
    # Connection management
    async with postgres_adapter.get_connection() as conn:
        data = await conn.fetch_all("SELECT * FROM metrics")

The adapter system provides:
- Database-agnostic data access layer
- Consistent error handling across different database systems
- Performance optimization through connection pooling
- Support for both synchronous and asynchronous operations
- Easy switching between database backends
"""

# Import adapter classes for easy access
from backend.adapters.base import DBReaderAdapter, DBReaderConfig, QueryResult
from backend.adapters.mysql import MySQLReader
from backend.adapters.postgres import PostgresReader

# Export all adapter components
__all__ = [
    'DBReaderAdapter',
    'DBReaderConfig',
    'QueryResult',
    'MySQLReader',
    'PostgresReader'
]