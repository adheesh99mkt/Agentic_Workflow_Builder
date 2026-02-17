# Builders Table Architecture Explanation

## 🏗️ What the Builders Table Actually Stores

The `builders` table in your database **does NOT store the actual builder implementation code**. Instead, it stores **metadata and configuration definitions** for the agent builder engines.

## 📊 Current Database Content

Based on the inspection, your builders table contains:

### 1. Report Builder
- **Type**: `report`
- **Purpose**: KPI dashboards, aggregations, trend reports
- **Status**: Active
- **Version**: 1.0
- **Location**: Metadata in DB, actual logic in `backend/agents/report_builder.py`

### 2. Analysis Builder  
- **Type**: `analyst`
- **Purpose**: Pattern detection, risk analysis, anomaly detection
- **Status**: Active
- **Version**: 1.0
- **Location**: Metadata in DB, actual logic in `backend/agents/analysis_builder.py`

### 3. Domain Expert Builder
- **Type**: `domain`
- **Purpose**: Industry templates, domain vocabulary
- **Status**: Active
- **Version**: 1.0
- **Location**: Metadata in DB, actual logic in `backend/agents/domain_expert_builder.py`

## 🗃️ What Each Builder Record Contains

```sql
-- Builder record structure
{
  "id": "uuid",
  "name": "Human readable name",
  "type": "report|analyst|domain",
  "version": "1.0",
  "status": "active|deprecated|disabled",
  "description": "Brief capability description",
  "config_json": {},  -- Workspace-specific configurations
  "capabilities": []  -- List of specific features
}
```

## 🚫 What's NOT in the Database

The actual **implementation logic** lives in separate Python files:
- `backend/agents/report_builder.py` - Report generation algorithms
- `backend/agents/analysis_builder.py` - Analysis and detection logic
- `backend/agents/domain_expert_builder.py` - Domain intelligence

## 🎯 Why This Architecture?

This **decoupled approach** provides several key benefits:

### ✅ Independent Evolution
- Each builder can be updated without affecting others
- New builders can be added without schema migrations
- Version control for builder behavior

### ✅ Workspace Customization
- Different workspaces can use different builder versions
- Enable/disable specific builders per workspace
- A/B testing of builder configurations

### ✅ Runtime Flexibility
- Hot-swapping builder versions
- Dynamic builder registration
- Plugin-based architecture

### ✅ Security & Governance
- Centralized builder approval process
- Version pinning for compliance
- Audit trail of builder usage

## 🔄 How It Works Together

1. **Database**: Stores which builders are available and their configurations
2. **Agent Registry**: Dynamically loads builder implementations at runtime
3. **Orchestrator**: Routes user requests to appropriate builders
4. **Builder Code**: Contains the actual AI logic and processing

## 📈 Future Expansion

This architecture allows you to easily:
- Add new builder types (e.g., "Visualization Builder")
- Implement builder versioning with rollback capabilities
- Create workspace-specific builder configurations
- Enable marketplace-style builder plugins
- Implement builder performance monitoring

The database acts as a **catalog and configuration store**, while the actual intelligence resides in the decoupled builder implementations.