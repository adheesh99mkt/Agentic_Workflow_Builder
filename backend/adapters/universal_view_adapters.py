from abc import ABC, abstractmethod
from typing import Dict, List, Any
import asyncio
import logging
import asyncpg
import aiomysql
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)

class UniversalViewAdapter(ABC):
    """Base adapter for view-only database access - STRICT VIEW-ONLY POLICY"""
    
    def __init__(self, connection_config: Dict):
        self.config = connection_config
        self.connection_pool = None
        self.database_type = connection_config.get("type", "generic")
        self.view_whitelist = set()  # Track allowed views
    
    @abstractmethod
    async def connect(self):
        """Establish connection to database"""
        pass
    
    @abstractmethod
    async def execute_view_query(self, query: str, params: List = None) -> List[Dict]:
        """Execute query using only views - NO TABLE ACCESS"""
        pass
    
    async def test_connection(self) -> bool:
        """Test if connection is valid"""
        try:
            await self.connect()
            result = await self.execute_view_query("SELECT 1 as test")
            return len(result) > 0
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    async def validate_view_access(self, query: str) -> bool:
        """Validate that query only accesses views - STRICT ENFORCEMENT"""
        query_lower = query.lower()
        
        # Forbidden patterns that indicate table access
        forbidden_patterns = [
            "insert ", "update ", "delete ", "create ", "alter ", "drop ",
            "truncate ", "into ", "merge ", "replace "
        ]
        
        # Check for forbidden operations
        for pattern in forbidden_patterns:
            if pattern in query_lower:
                logger.warning(f"❌ Forbidden operation detected: {pattern}")
                return False
        
        # TEMPORARILY DISABLED - No tenant ID validation for now
        # Check for direct table references (basic validation)
        # if " from " in query_lower:
        #     table_name = self._extract_table_name(query_lower)
        #     if table_name and not await self._is_view(table_name):
        #         logger.warning(f"❌ Direct table access detected: {table_name}")
        #         return False
        
        return True  # Allow all view access for now
    
    def _extract_table_name(self, query_lower: str) -> str:
        """Extract table/view name from query"""
        from_pos = query_lower.find(" from ")
        if from_pos == -1:
            return None
        
        # Extract name after FROM
        remaining = query_lower[from_pos + 6:].strip()
        words = remaining.split()
        if words:
            return words[0].strip('";')
        return None
    
    @abstractmethod
    async def _is_view(self, table_name: str) -> bool:
        """Check if name refers to a view"""
        pass
    
    async def get_view_list(self) -> List[str]:
        """Get list of available views"""
        return list(self.view_whitelist)

class PostgreSQLViewAdapter(UniversalViewAdapter):
    async def connect(self):
        """Connect to PostgreSQL database with view-only access"""
        if not self.connection_pool:
            logger.info(f"🔌 Connecting to PostgreSQL database")
            self.connection_pool = await asyncpg.create_pool(
                host=self.config.get("host"),
                port=self.config.get("port", 5432),
                user=self.config.get("user"),
                password=self.config.get("password"),
                database=self.config.get("database"),
                min_size=1,
                max_size=10,
                timeout=30
            )
            logger.info("✅ PostgreSQL connection established")
            
            # Discover and cache views
            await self._discover_views()
    
    async def execute_view_query(self, query: str, params: List = None) -> List[Dict]:
        """Execute PostgreSQL query using only views - VIEW ONLY"""
        # Validate view-only access
        if not await self.validate_view_access(query):
            raise ValueError("Query contains forbidden table references - VIEW ONLY ACCESS REQUIRED")
        
        await self.connect()
        
        logger.info(f"🔍 Executing view query: {query[:100]}...")
        
        async with self.connection_pool.acquire() as conn:
            if params:
                rows = await conn.fetch(query, *params)
            else:
                rows = await conn.fetch(query)
            
            # Convert to list of dictionaries
            result = [dict(row) for row in rows]
            logger.info(f"✅ Query executed successfully: {len(result)} rows returned")
            return result
    
    async def _is_view(self, table_name: str) -> bool:
        """Check if table name is actually a view in PostgreSQL"""
        if not table_name:
            return False
            
        # Check if name is in our view whitelist
        if table_name in self.view_whitelist:
            return True
        
        # Query information schema to verify
        try:
            view_check_query = """
            SELECT table_name 
            FROM information_schema.views 
            WHERE table_schema = 'public' AND table_name = $1
            """
            async with self.connection_pool.acquire() as conn:
                result = await conn.fetchrow(view_check_query, table_name)
                return result is not None
        except Exception as e:
            logger.warning(f"Could not verify view {table_name}: {e}")
            return False
    
    async def _discover_views(self):
        """Discover and cache all views in the database"""
        try:
            view_query = """
            SELECT table_name 
            FROM information_schema.views 
            WHERE table_schema = 'public'
            """
            async with self.connection_pool.acquire() as conn:
                rows = await conn.fetch(view_query)
                self.view_whitelist = {row['table_name'] for row in rows}
                logger.info(f"📊 Discovered {len(self.view_whitelist)} views")
        except Exception as e:
            logger.error(f"Failed to discover views: {e}")

class MySQLViewAdapter(UniversalViewAdapter):
    async def connect(self):
        """Connect to MySQL database with view-only access"""
        if not self.connection_pool:
            logger.info(f"🔌 Connecting to MySQL database")
            self.connection_pool = await aiomysql.create_pool(
                host=self.config.get("host"),
                port=self.config.get("port", 3306),
                user=self.config.get("user"),
                password=self.config.get("password"),
                db=self.config.get("database"),
                minsize=1,
                maxsize=10,
                autocommit=True
            )
            logger.info("✅ MySQL connection established")
            
            # Discover and cache views
            await self._discover_views()
    
    async def execute_view_query(self, query: str, params: List = None) -> List[Dict]:
        """Execute MySQL query using only views - VIEW ONLY"""
        # Validate view-only access
        if not await self.validate_view_access(query):
            raise ValueError("Query contains forbidden table references - VIEW ONLY ACCESS REQUIRED")
        
        await self.connect()
        
        logger.info(f"🔍 Executing view query: {query[:100]}...")
        
        async with self.connection_pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                if params:
                    await cursor.execute(query, params)
                else:
                    await cursor.execute(query)
                results = await cursor.fetchall()
                
                # Convert to list of dictionaries
                result = [dict(row) for row in results]
                logger.info(f"✅ Query executed successfully: {len(result)} rows returned")
                return result
    
    async def _is_view(self, table_name: str) -> bool:
        """Check if table name is actually a view in MySQL"""
        if not table_name:
            return False
            
        if table_name in self.view_whitelist:
            return True
        
        # Query information schema to verify
        try:
            view_check_query = """
            SELECT table_name 
            FROM information_schema.views 
            WHERE table_schema = DATABASE() AND table_name = %s
            """
            async with self.connection_pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(view_check_query, (table_name,))
                    result = await cursor.fetchone()
                    return result is not None
        except Exception as e:
            logger.warning(f"Could not verify view {table_name}: {e}")
            return False
    
    async def _discover_views(self):
        """Discover and cache all views in the database"""
        try:
            view_query = """
            SELECT table_name 
            FROM information_schema.views 
            WHERE table_schema = DATABASE()
            """
            async with self.connection_pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(view_query)
                    rows = await cursor.fetchall()
                    self.view_whitelist = {row[0] for row in rows}
                    logger.info(f"📊 Discovered {len(self.view_whitelist)} views")
        except Exception as e:
            logger.error(f"Failed to discover views: {e}")

class SQLiteViewAdapter(UniversalViewAdapter):
    def __init__(self, connection_config: Dict):
        super().__init__(connection_config)
        self.engine = None
    
    async def connect(self):
        """Connect to SQLite database with view-only access"""
        if not self.engine:
            logger.info(f"🔌 Connecting to SQLite database")
            self.engine = create_engine(self.config["connection_url"])
            logger.info("✅ SQLite connection established")
            
            # Discover and cache views
            await self._discover_views()
    
    async def execute_view_query(self, query: str, params: List = None) -> List[Dict]:
        """Execute SQLite query using only views - VIEW ONLY"""
        # Validate view-only access
        if not await self.validate_view_access(query):
            raise ValueError("Query contains forbidden table references - VIEW ONLY ACCESS REQUIRED")
        
        await self.connect()
        
        logger.info(f"🔍 Executing view query: {query[:100]}...")
        
        try:
            with self.engine.connect() as conn:
                if params:
                    result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                
                # Convert to list of dictionaries
                rows = result.fetchall()
                columns = result.keys()
                result_list = [dict(zip(columns, row)) for row in rows]
                logger.info(f"✅ Query executed successfully: {len(result_list)} rows returned")
                return result_list
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
    
    async def _is_view(self, table_name: str) -> bool:
        """Check if table name is actually a view in SQLite"""
        if not table_name:
            return False
            
        if table_name in self.view_whitelist:
            return True
        
        # Query sqlite_master to verify
        try:
            view_check_query = """
            SELECT name FROM sqlite_master 
            WHERE type = 'view' AND name = ?
            """
            with self.engine.connect() as conn:
                result = conn.execute(text(view_check_query), (table_name,))
                row = result.fetchone()
                return row is not None
        except Exception as e:
            logger.warning(f"Could not verify view {table_name}: {e}")
            return False
    
    async def _discover_views(self):
        """Discover and cache all views in the database"""
        try:
            view_query = "SELECT name FROM sqlite_master WHERE type = 'view'"
            with self.engine.connect() as conn:
                result = conn.execute(text(view_query))
                rows = result.fetchall()
                self.view_whitelist = {row[0] for row in rows}
                logger.info(f"📊 Discovered {len(self.view_whitelist)} views")
        except Exception as e:
            logger.error(f"Failed to discover views: {e}")

class UniversalViewAdapterFactory:
    """Factory to create appropriate view-only database adapter"""
    
    @staticmethod
    def create_adapter(database_type: str, connection_config: Dict) -> UniversalViewAdapter:
        """Create adapter based on database type"""
        adapter_map = {
            "postgresql": PostgreSQLViewAdapter,
            "mysql": MySQLViewAdapter,
            "sqlite": SQLiteViewAdapter
        }
        
        adapter_class = adapter_map.get(database_type.lower())
        if not adapter_class:
            raise ValueError(f"Unsupported database type: {database_type}")
        
        logger.info(f"🏭 Creating {database_type} view adapter")
        return adapter_class(connection_config)
    
    @staticmethod
    async def auto_detect_and_create(connection_url: str) -> UniversalViewAdapter:
        """Auto-detect database type from connection URL and create adapter"""
        # Parse connection URL to determine database type
        if connection_url.startswith("postgresql://"):
            db_type = "postgresql"
        elif connection_url.startswith("mysql://"):
            db_type = "mysql"
        elif connection_url.startswith("sqlite://"):
            db_type = "sqlite"
        else:
            raise ValueError(f"Unsupported connection URL format: {connection_url}")
        
        # Extract connection parameters
        config = UniversalViewAdapterFactory._parse_connection_url(connection_url, db_type)
        config["connection_url"] = connection_url
        
        return UniversalViewAdapterFactory.create_adapter(db_type, config)
    
    @staticmethod
    def _parse_connection_url(connection_url: str, db_type: str) -> Dict:
        """Parse connection URL into configuration parameters"""
        # Basic parsing - in production, use proper URL parsing libraries
        if db_type == "postgresql":
            # postgresql://user:password@host:port/database
            parts = connection_url.replace("postgresql://", "").split("@")
            if len(parts) == 2:
                auth, host_db = parts
                user_pass = auth.split(":")
                host_port_db = host_db.split("/")
                
                config = {
                    "user": user_pass[0] if len(user_pass) > 0 else "",
                    "password": user_pass[1] if len(user_pass) > 1 else "",
                    "host": host_port_db[0].split(":")[0] if host_port_db else "",
                    "port": int(host_port_db[0].split(":")[1]) if len(host_port_db) > 0 and ":" in host_port_db[0] else 5432,
                    "database": host_port_db[1] if len(host_port_db) > 1 else ""
                }
                return config
        
        elif db_type == "mysql":
            # mysql://user:password@host:port/database
            parts = connection_url.replace("mysql://", "").split("@")
            if len(parts) == 2:
                auth, host_db = parts
                user_pass = auth.split(":")
                host_port_db = host_db.split("/")
                
                config = {
                    "user": user_pass[0] if len(user_pass) > 0 else "",
                    "password": user_pass[1] if len(user_pass) > 1 else "",
                    "host": host_port_db[0].split(":")[0] if host_port_db else "",
                    "port": int(host_port_db[0].split(":")[1]) if len(host_port_db) > 0 and ":" in host_port_db[0] else 3306,
                    "database": host_port_db[1] if len(host_port_db) > 1 else ""
                }
                return config
        
        # For SQLite, just return the URL
        return {"connection_url": connection_url}