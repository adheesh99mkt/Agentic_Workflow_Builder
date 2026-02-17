# Agentic Workflow Builder - Internal Technical Documentation

## System Architecture

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │   Browser   │  │ Mobile App  │  │  API Client │  │  CLI    │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
└─────────────────────────┬───────────────────────────────────────┘
                          │ HTTPS/TLS
┌─────────────────────────▼───────────────────────────────────────┐
│                      LOAD BALANCER                              │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │   NGINX     │  │   Traefik   │  │   HAProxy   │  │  Caddy  │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                    API GATEWAY LAYER                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                    FastAPI Application                      │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │ │
│  │  │   Routers   │  │ Middleware  │  │   Exception Handlers│ │ │
│  │  └─────────────┘  └─────────────┘  └─────────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                   BUSINESS LOGIC LAYER                          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │  Services   │  │   Models    │  │Validators   │  │  Utils  │ │
│  │             │  │             │  │             │  │         │ │
│  │ - Profile   │  │ - Database  │  │ - Request   │  │ - Cache │ │
│  │ - Shared    │  │ - Entities  │  │ - Response  │  │ - Crypto│ │
│  │ - Developer │  │ - Schemas   │  │ - Business  │  │ - Helpers│ │
│  │ - Admin     │  │             │  │             │  │         │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                    AGENT ENGINE LAYER                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │ ReportAgent │  │AnalysisAgent│  │DomainExpert │  │Registry │ │
│  │             │  │             │  │             │  │         │ │
│  │ - SQL Gen   │  │ - Statistics│  │ - Templates │  │ - Loader│ │
│  │ - Viz Plan  │  │ - Anomaly   │  │ - Mapping   │  │ - Config│ │
│  │ - Execution │  │ - Quality   │  │ - Enrichment│  │         │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                   DATA ACCESS LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │ PostgreSQL  │  │   Redis     │  │ Keycloak    │  │  Files  │ │
│  │   Adapter   │  │   Cache     │  │   IAM       │  │ Storage │ │
│  │             │  │             │  │             │  │         │ │
│  │ - AsyncPG   │  │ - Sessions  │  │ - Auth      │  │ - Logs  │ │
│  │ - Queries   │  │ - Tokens    │  │ - Roles     │  │ - Temp  │ │
│  │ - Migrations│  │ - Locks     │  │ - Users     │  │         │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Backend Architecture Deep Dive

### Project Structure

```
backend/
├── adapters/                 # Database adapters and connection managers
│   ├── base.py              # Base adapter classes and interfaces
│   ├── mysql.py             # MySQL database adapter
│   └── postgres.py          # PostgreSQL database adapter
├── agents/                  # AI agent engines and orchestration
│   ├── base.py              # Base agent engine and registry
│   ├── report_agent.py      # Report generation agent
│   ├── analysis_agent.py    # Data analysis agent
│   └── domain_expert.py     # Domain-specific intelligence agent
├── api/                     # API routers and endpoints
│   ├── administration/      # Administrative APIs
│   ├── developer/          # Developer tools APIs
│   ├── home/               # Dashboard and monitoring APIs
│   ├── profile/            # User profile and authentication APIs
│   ├── settings/           # System configuration APIs
│   ├── studio/             # Agent studio and workflow APIs
│   └── __init__.py         # API router aggregation
├── middleware/              # Custom middleware components
│   ├── auth.py             # Authentication middleware
│   ├── cors.py             # CORS configuration
│   ├── logging.py          # Request/response logging
│   ├── rate_limit.py       # Rate limiting middleware
│   └── workspace.py        # Workspace context middleware
├── migrations/              # Database migration scripts
│   ├── 001_initial.py      # Initial database schema
│   ├── 002_roles.py        # Role and permission system
│   └── ...                 # Additional migrations
├── models/                  # Database models and schemas
│   ├── db_class.py         # Database model base classes
│   ├── entities.py         # Core entity models
│   └── schemas.py          # Pydantic validation schemas
├── scripts/                 # Utility scripts and setup tools
│   ├── seed.py             # Database seeding scripts
│   ├── setup_menu.py       # Menu system initialization
│   └── migrate.py          # Migration execution tools
├── services/                # Business logic services
│   ├── administration/     # Administrative services
│   ├── developer/          # Developer tool services
│   ├── profile/            # User profile services
│   ├── shared/             # Shared utility services
│   └── studio/             # Studio-related services
├── utils/                   # Utility functions and helpers
│   ├── db_helpers.py       # Database utility functions
│   ├── menu_based_router.py # Dynamic menu-based routing
│   ├── permission_checker.py # Permission validation utilities
│   └── validators.py       # Data validation utilities
├── workers/                 # Background task workers
│   ├── task_queue.py       # Task queue implementation
│   └── worker_pool.py      # Worker pool management
├── config.py               # Application configuration
├── database.py             # Database connection and session management
├── main.py                 # Application entry point
└── requirements.txt        # Python dependencies
```

### Core Components Analysis

#### 1. Database Layer

**database.py**
- SQLAlchemy async engine configuration
- Session factory with connection pooling
- Base declarative class for models
- Migration system integration
- Health check and connection monitoring

**Models Structure**
```python
# Base model class
class Base(DeclarativeBase):
    __abstract__ = True
    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

# Example entity model
class Workspace(Base):
    __tablename__ = "workspaces"
    
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[WorkspaceStatus] = mapped_column(WorkspaceStatusEnum, default=WorkspaceStatus.ACTIVE)
    
    # Relationships
    users: Mapped[List["User"]] = relationship("User", back_populates="workspace")
    roles: Mapped[List["WorkspaceRole"]] = relationship("WorkspaceRole", back_populates="workspace")
```

#### 2. Authentication and Authorization

**Keycloak Integration**
- Master realm authentication flow
- Client role mapping and synchronization
- Token validation and refresh mechanisms
- User session management
- Role-based permission checking

**Middleware Chain**
```
Request → CORS → Authentication → Workspace Context → Rate Limiting → Business Logic → Response
```

**Permission System**
- Hierarchical role structure (Platform Admin → Workspace Admin → Developer → User)
- Resource-based access control (RBAC)
- Permission inheritance and override mechanisms
- Real-time permission validation

#### 3. Agent Engine Architecture

**Base Agent Engine**
```python
class AgentEngine(ABC):
    @abstractmethod
    async def execute(self, context: AgentContext) -> AgentExecutionResult:
        """Execute the agent with given context"""
        pass
    
    @abstractmethod
    def validate_context(self, context: AgentContext) -> bool:
        """Validate execution context"""
        pass
    
    @property
    @abstractmethod
    def capabilities(self) -> List[str]:
        """List of agent capabilities"""
        pass
```

**Agent Registry Pattern**
- Dynamic agent registration and discovery
- Plugin-based architecture for extensibility
- Configuration-driven agent initialization
- Health monitoring and performance metrics

**Execution Context Management**
- Context serialization and deserialization
- State persistence across execution phases
- Error handling and recovery mechanisms
- Execution logging and audit trails

#### 4. API Layer Implementation

**Router Organization**
```python
# api/__init__.py - Router aggregation
from fastapi import APIRouter

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(authentication.router, tags=["Authentication"])
api_router.include_router(workspaces.router, prefix="/workspaces", tags=["Workspaces"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agents"])
```

**Request/Response Validation**
- Pydantic models for data validation
- Custom validators for business rules
- Error response standardization
- Request logging and monitoring

**Exception Handling**
```python
@app.exception_handler(ValidationException)
async def validation_exception_handler(request: Request, exc: ValidationException):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "details": exc.errors(),
            "timestamp": datetime.now().isoformat()
        }
    )
```

#### 5. Middleware Stack

**Authentication Middleware**
- JWT token validation and parsing
- User context injection into request state
- Session management and refresh
- Logout and token revocation

**Workspace Context Middleware**
- Workspace identification from request headers
- Permission validation for workspace access
- Context injection for downstream services
- Cross-workspace access control

**Rate Limiting Middleware**
- Token bucket algorithm implementation
- Per-user and per-IP rate limits
- Configurable limit tiers
- Rate limit exceeded responses

#### 6. Service Layer Design

**Service Base Pattern**
```python
class BaseService:
    def __init__(self, db_session: AsyncSession):
        self.db = db_session
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.db.close()
```

**Class-Based Service Architecture**
- Dependency injection through constructor
- Async context manager pattern
- Standardized error handling
- Logging and monitoring integration

**Service Instance Management**
```python
# services/__init__.py
from .profile.keycloak_client import KeycloakClient
from .shared.cache_manager import CacheManager

keycloak_service = KeycloakClient()
cache_service = CacheManager()

__all__ = ['keycloak_service', 'cache_service']
```

#### 7. Database Adapters

**Adapter Interface**
```python
class DatabaseAdapter(ABC):
    @abstractmethod
    async def connect(self) -> bool:
        pass
    
    @abstractmethod
    async def execute_query(self, query: str, params: dict = None) -> QueryResult:
        pass
    
    @abstractmethod
    async def get_schema_info(self) -> dict:
        pass
    
    @abstractmethod
    async def validate_connection(self) -> bool:
        pass
```

**Connection Pooling**
- Async connection pool management
- Health check and failover mechanisms
- Query timeout and retry logic
- Connection lifecycle management

#### 8. Utility Systems

**Dynamic Menu-Based Routing**
- Database-driven route registration
- Permission-aware route generation
- Runtime route modification
- Menu item to API endpoint mapping

**Caching Strategy**
- Multi-level cache hierarchy (Redis + In-memory)
- Cache invalidation policies
- Cache warming strategies
- Performance monitoring

**Data Validation Pipeline**
- Schema validation for database queries
- Business rule validation
- Cross-field validation
- Validation error aggregation

## Security Implementation

### Authentication Flow

```
1. User Authentication Request
   ↓
2. Keycloak Authentication
   ↓
3. Token Generation (Access + Refresh)
   ↓
4. Token Validation Middleware
   ↓
5. User Context Injection
   ↓
6. Permission Validation
   ↓
7. Business Logic Execution
```

### Authorization Model

**Role Hierarchy**
```
Platform Admin
├── Workspace Admin
│   ├── Developer
│   │   └── User
│   └── Viewer
└── System Operator
```

**Permission Types**
- **Resource Permissions**: CRUD operations on specific resources
- **Action Permissions**: Execution of specific actions
- **Scope Permissions**: Access scope limitations
- **Context Permissions**: Context-dependent access rules

### Data Protection

**Encryption Strategy**
- AES-256 for sensitive data at rest
- TLS 1.3 for data in transit
- Key rotation policies
- Hardware security module (HSM) integration

**Audit Logging**
- Comprehensive activity logging
- Immutable log storage
- Real-time log analysis
- Compliance reporting

## Performance Optimization

### Database Optimization

**Query Optimization**
- Index strategy and management
- Query plan analysis
- Connection pooling tuning
- Read replica configuration

**Caching Strategy**
```python
class CacheManager:
    def __init__(self):
        self.redis = redis.Redis(host='localhost', port=6379, db=0)
        self.local_cache = {}
    
    async def get_with_fallback(self, key: str, fallback_func, ttl: int = 300):
        # Try local cache first
        if key in self.local_cache:
            return self.local_cache[key]
        
        # Try Redis cache
        cached = await self.redis.get(key)
        if cached:
            return json.loads(cached)
        
        # Fallback to source and cache result
        result = await fallback_func()
        await self.set(key, result, ttl)
        return result
```

### API Performance

**Response Optimization**
- Pagination for large result sets
- Field selection and filtering
- Response compression (gzip)
- ETag and conditional requests

**Load Testing Strategy**
- Concurrent user simulation
- Stress testing scenarios
- Performance baseline establishment
- Bottleneck identification

## Monitoring and Observability

### Logging Architecture

**Structured Logging**
```python
logger.info(
    "Agent execution completed",
    extra={
        "agent_id": agent_id,
        "workspace_id": workspace_id,
        "execution_time": execution_time,
        "result_status": result_status
    }
)
```

**Log Levels and Categories**
- **DEBUG**: Detailed diagnostic information
- **INFO**: General operational information
- **WARNING**: Warning conditions
- **ERROR**: Error conditions
- **CRITICAL**: Critical error conditions

### Metrics Collection

**Key Performance Indicators**
- API response times
- Database query performance
- Cache hit ratios
- Error rates and patterns
- Resource utilization

**Custom Metrics**
```python
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('api_requests_total', 'Total API requests')
REQUEST_DURATION = Histogram('api_request_duration_seconds', 'API request duration')
```

### Health Checks

**Component Health Monitoring**
- Database connectivity
- Cache service availability
- External service dependencies
- Disk space and memory usage

**Health Check Endpoints**
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "components": {
            "database": await check_database_health(),
            "cache": await check_cache_health(),
            "keycloak": await check_keycloak_health()
        },
        "timestamp": datetime.now().isoformat()
    }
```

## Deployment Architecture

### Container Orchestration

**Docker Compose Configuration**
```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/platform
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
      - keycloak
  
  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=platform
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
```

### Environment Configuration

**Configuration Management**
- Environment-specific configuration files
- Secret management through environment variables
- Configuration validation at startup
- Runtime configuration updates

**Deployment Environments**
- **Development**: Local development with hot reload
- **Staging**: Pre-production testing environment
- **Production**: Live production environment
- **Disaster Recovery**: Backup production environment

## Testing Strategy

### Test Architecture

**Test Types Hierarchy**
```
Unit Tests (Functions/Methods)
├── Integration Tests (Component Interactions)
├── API Tests (Endpoint Validation)
├── End-to-End Tests (Full Workflow)
└── Performance Tests (Load/Scalability)
```

**Test Data Management**
- Database seeding for consistent test data
- Mock service implementations
- Test data isolation and cleanup
- Test data generation utilities

### Quality Assurance

**Code Quality Metrics**
- Code coverage requirements (>85%)
- Static code analysis
- Security scanning
- Performance benchmarking

**Continuous Integration**
- Automated testing on code commits
- Deployment pipeline validation
- Security scanning integration
- Performance regression detection

## Maintenance and Operations

### Backup and Recovery

**Data Backup Strategy**
- Automated daily database backups
- Incremental backup implementation
- Backup retention policies
- Recovery point objectives (RPO)

**Disaster Recovery Plan**
- Multi-region deployment strategy
- Failover automation
- Recovery time objectives (RTO)
- Business continuity procedures

### Update Management

**Version Control Strategy**
- Semantic versioning (MAJOR.MINOR.PATCH)
- Feature branch workflow
- Release candidate testing
- Rollback procedures

**Migration Management**
- Database schema migrations
- Data migration scripts
- Configuration migration tools
- Zero-downtime deployment strategies

## Troubleshooting Guide

### Common Issues and Solutions

**Database Connection Issues**
- Connection pool exhaustion
- Query timeout errors
- Deadlock detection
- Schema migration failures

**Authentication Problems**
- Token expiration handling
- Keycloak synchronization issues
- Role mapping conflicts
- Session management errors

**Performance Bottlenecks**
- Slow query identification
- Cache miss optimization
- Memory leak detection
- Resource contention resolution

### Diagnostic Tools

**Monitoring Dashboards**
- Real-time system metrics
- Error rate tracking
- Performance trend analysis
- Resource utilization visualization

**Debugging Utilities**
- Request tracing and logging
- Database query analysis
- Memory profiling tools
- Network performance monitoring