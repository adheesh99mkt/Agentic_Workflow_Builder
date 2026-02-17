# 🔌 Complete Decoupling Architecture - Blueprint System

## 🎯 Core Principle: Plugin-Based Architecture

**Every component is a plugin that can be added or removed independently.**

---

## 📐 System Architecture (Fully Decoupled)

```
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  API Endpoints (FastAPI)                                  │   │
│  │  - POST /api/v1/agents (uses registry to find builder)   │   │
│  │  - POST /api/v1/executions (uses mapper + query engine)  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REGISTRY LAYER (Decoupling Point)             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  BlueprintBuilderRegistry                                 │   │
│  │  {                                                        │   │
│  │    "report": ReportBuilder,                              │   │
│  │    "analysis": AnalysisBuilder,                          │   │
│  │    "forecast": ForecastBuilder,  ← Can add anytime       │   │
│  │    "optimization": OptimizationBuilder  ← Can add anytime│   │
│  │  }                                                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ ReportBuilder│    │AnalysisBuilder│   │ FutureBuilder│
│  (Plugin 1)  │    │  (Plugin 2)   │   │  (Plugin N)  │
│              │    │               │   │              │
│ Independent  │    │ Independent   │   │ Independent  │
│ Can be       │    │ Can be        │   │ Can be       │
│ removed      │    │ removed       │   │ added        │
└──────────────┘    └──────────────┘    └──────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ▼
                    Creates Blueprint
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SHARED SERVICES (Stateless)                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Schema Mapper (works with ANY blueprint)                │   │
│  │  Query Engine (works with ANY mapped blueprint)          │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔌 Decoupling Points

### 1. Blueprint Builders (Completely Independent)

Each builder is a **self-contained plugin**:

```python
# Report Builder - Plugin 1
class ReportBuilder(BlueprintBuilder):
    def __init__(self):
        super().__init__(builder_type="report", version="1.0")
    
    async def create_blueprint(self, context: BuilderContext) -> Blueprint:
        # Creates ReportBlueprint
        # Completely independent logic
        pass

# Analysis Builder - Plugin 2
class AnalysisBuilder(BlueprintBuilder):
    def __init__(self):
        super().__init__(builder_type="analysis", version="1.0")
    
    async def create_blueprint(self, context: BuilderContext) -> Blueprint:
        # Creates AnalysisBlueprint
        # Completely independent logic
        pass

# Future: Forecast Builder - Plugin 3
class ForecastBuilder(BlueprintBuilder):
    def __init__(self):
        super().__init__(builder_type="forecast", version="1.0")
    
    async def create_blueprint(self, context: BuilderContext) -> Blueprint:
        # Creates ForecastBlueprint
        # Can be added WITHOUT touching other builders
        pass
```

**Key Point:** Each builder:
- ✅ Has its own file
- ✅ Has its own logic
- ✅ Can be added/removed independently
- ✅ Doesn't know about other builders
- ✅ Only depends on base interface

---

### 2. Schema Mapper (Stateless Service)

**Works with ANY blueprint type:**

```python
class SchemaMapper:
    async def map_blueprint_to_schema(
        self,
        blueprint: Blueprint,  # ANY blueprint type
        workspace_schema: Dict[str, Any]
    ) -> MappedBlueprint:
        # Maps business concepts to actual schema
        # Doesn't care which builder created the blueprint
        pass
```

**Key Point:**
- ✅ Stateless
- ✅ Works with any blueprint
- ✅ No coupling to specific builders
- ✅ Can be enhanced independently

---

### 3. Query Engine (Stateless Service)

**Works with ANY mapped blueprint:**

```python
class QueryGenerationEngine:
    async def generate_sql(
        self,
        mapped_blueprint: MappedBlueprint  # ANY blueprint type
    ) -> str:
        # Generates SQL based on blueprint type
        # Uses polymorphism to handle different types
        pass
```

**Key Point:**
- ✅ Stateless
- ✅ Works with any mapped blueprint
- ✅ Extensible for new blueprint types
- ✅ No coupling to specific builders

---

## 🔄 How to Add a New Builder (Zero Impact)

### Step 1: Create the Builder

```python
# backend/blueprints/builders/forecast_builder.py

from blueprints.base import BlueprintBuilder, BuilderContext
from blueprints.models import Blueprint, ForecastBlueprint

class ForecastBuilder(BlueprintBuilder):
    """
    New builder for forecasting
    
    This is COMPLETELY INDEPENDENT.
    No changes needed to existing builders.
    """
    
    def __init__(self):
        super().__init__(builder_type="forecast", version="1.0")
    
    async def create_blueprint(
        self,
        context: BuilderContext
    ) -> ForecastBlueprint:
        # Your forecasting logic here
        return ForecastBlueprint(...)
```

### Step 2: Register the Builder

```python
# backend/main.py or startup script

from blueprints.base import register_builder
from blueprints.builders.forecast_builder import ForecastBuilder

# Register at startup
register_builder("forecast", ForecastBuilder)
```

### Step 3: That's It!

**No changes needed to:**
- ❌ Other builders
- ❌ Schema mapper
- ❌ Query engine
- ❌ API endpoints (they use the registry)
- ❌ Database models
- ❌ Frontend (it queries available builders)

---

## 🗑️ How to Remove a Builder (Zero Impact)

### Option 1: Unregister at Runtime

```python
from blueprints.base import blueprint_builder_registry

# Remove analysis builder
blueprint_builder_registry.unregister("analysis")
```

### Option 2: Don't Register at Startup

```python
# backend/main.py

# Only register the builders you want
register_builder("report", ReportBuilder)
# Don't register analysis builder
# register_builder("analysis", AnalysisBuilder)  # Commented out
```

### Option 3: Delete the File

```bash
# Simply delete the builder file
rm backend/blueprints/builders/analysis_builder.py
```

**Impact:**
- ✅ Other builders continue working
- ✅ Schema mapper continues working
- ✅ Query engine continues working
- ✅ System remains stable

---

## 📦 File Structure (Decoupled)

```
backend/
├── blueprints/
│   ├── __init__.py                    # Package exports
│   ├── base.py                        # Builder interface + Registry
│   ├── models.py                      # Shared blueprint models
│   ├── mapper.py                      # Stateless mapper service
│   ├── query_engine.py                # Stateless query service
│   └── builders/                      # Independent builder plugins
│       ├── __init__.py
│       ├── report_builder.py          # Plugin 1 (independent)
│       ├── analysis_builder.py        # Plugin 2 (independent)
│       ├── forecast_builder.py        # Plugin 3 (can add anytime)
│       └── optimization_builder.py    # Plugin 4 (can add anytime)
```

**Each builder file is:**
- ✅ Self-contained
- ✅ Independent
- ✅ Can be added/removed
- ✅ Doesn't affect others

---

## 🎯 Comparison: Old vs New

### Old Agent System (Already Decoupled)

```python
# agents/base.py
class AgentEngine(ABC):
    @abstractmethod
    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        pass

# agents/report_agent.py
class ReportAgentEngine(AgentEngine):
    # Independent plugin
    pass

# agents/analysis_agent.py
class AnalysisAgentEngine(AgentEngine):
    # Independent plugin
    pass

# Registry
agent_registry = AgentEngineRegistry()
agent_registry.register("report", ReportAgentEngine)
agent_registry.register("analysis", AnalysisAgentEngine)
```

### New Blueprint System (Same Decoupling)

```python
# blueprints/base.py
class BlueprintBuilder(ABC):
    @abstractmethod
    async def create_blueprint(self, context: BuilderContext) -> Blueprint:
        pass

# blueprints/builders/report_builder.py
class ReportBuilder(BlueprintBuilder):
    # Independent plugin
    pass

# blueprints/builders/analysis_builder.py
class AnalysisBuilder(BlueprintBuilder):
    # Independent plugin
    pass

# Registry
blueprint_builder_registry = BlueprintBuilderRegistry()
blueprint_builder_registry.register("report", ReportBuilder)
blueprint_builder_registry.register("analysis", AnalysisBuilder)
```

**Same pattern, same decoupling!**

---

## ✅ Decoupling Checklist

### Builder Independence
- ✅ Each builder is in its own file
- ✅ Each builder has its own class
- ✅ Builders don't import each other
- ✅ Builders only depend on base interface
- ✅ Builders can be added without code changes
- ✅ Builders can be removed without breaking others

### Service Independence
- ✅ Schema Mapper is stateless
- ✅ Query Engine is stateless
- ✅ Services work with any blueprint type
- ✅ Services can be enhanced independently

### Registry Pattern
- ✅ Central registry for discovery
- ✅ Runtime registration
- ✅ Runtime unregistration
- ✅ No hardcoded dependencies

---

## 🚀 Future Extensibility

### Easy to Add New Builders

1. **Forecast Builder** - Time series forecasting
2. **Optimization Builder** - Resource optimization
3. **Recommendation Builder** - Recommendation systems
4. **Classification Builder** - ML classification
5. **Clustering Builder** - Data clustering
6. **Sentiment Builder** - Sentiment analysis
7. **Compliance Builder** - Regulatory compliance checks

**Each can be added as an independent plugin!**

### Easy to Add New Services

1. **Blueprint Optimizer** - Optimize blueprints before mapping
2. **Blueprint Validator** - Validate blueprint completeness
3. **Blueprint Cache** - Cache frequently used blueprints
4. **Blueprint Versioning** - Track blueprint changes

**Each can be added without affecting builders!**

---

## 🎯 Summary

### The Blueprint System Maintains Complete Decoupling:

1. **Builders are Plugins**
   - Each builder is independent
   - Can be added/removed safely
   - Same pattern as current agent engines

2. **Services are Stateless**
   - Schema Mapper works with any blueprint
   - Query Engine works with any blueprint
   - No coupling between services and builders

3. **Registry Pattern**
   - Central discovery mechanism
   - Runtime registration/unregistration
   - No hardcoded dependencies

4. **Zero Impact Changes**
   - Add new builder → No impact on existing builders
   - Remove builder → No impact on remaining builders
   - Enhance service → No impact on builders

---

**Status:** ✅ Complete Decoupling Achieved
**Pattern:** Same as existing AgentEngineRegistry
**Extensibility:** Unlimited - add any number of builders
**Safety:** Removing a builder doesn't break the system
