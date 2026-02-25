"""
Schema API Router
Upload and manage workspace schema metadata
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm.attributes import flag_modified
from pydantic import BaseModel
import uuid
import datetime

from backend.database import get_db, set_workspace_context
from backend.models import Workspace, WorkspaceSchemaVersion, User
from backend.middleware.auth import get_current_user, require_any_role, require_any_permission, TokenData
from backend.services.developer.encryption import decrypt_credentials
from backend.services.developer.introspection import introspection_service, IntrospectionError
from backend.adapters.base import DBReaderConfig
import logging

logger = logging.getLogger(__name__)

schema_router = APIRouter(prefix="/schema", tags=["schema"])


from pydantic import BaseModel, Field

class SchemaUploadResponse(BaseModel):
    version: int
    tables_count: int
    views_count: int = 0
    uploaded_at: str


class CreateViewRequest(BaseModel):
    view_name: str = Field(..., description="Name of the view to create")
    view_definition: str = Field(..., description="SQL definition for the view")
    description: str = Field(default="", description="Optional description for the view")


async def get_workspace_by_id_or_slug(db: AsyncSession, identifier: str) -> Workspace:
    """Helper to find workspace by UUID or Slug"""
    try:
        # Try UUID first
        workspace_uuid = uuid.UUID(identifier)
        result = await db.execute(select(Workspace).where(Workspace.id == workspace_uuid))
    except ValueError:
        # If not a UUID, try Slug
        result = await db.execute(select(Workspace).where(Workspace.slug == identifier))
    
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(status_code=404, detail=f"Workspace '{identifier}' not found")
    return workspace


@schema_router.post("/scan")
async def scan_db_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Scan workspace database for schema metadata without saving
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    if not workspace.db_config or "encrypted" not in workspace.db_config:
        raise HTTPException(status_code=400, detail="Database configuration missing")
        
    try:
        creds = decrypt_credentials(workspace.db_config["encrypted"])
        config = DBReaderConfig(
            host=creds["host"],
            port=creds["port"],
            database=creds["database"],
            username=creds["username"],
            password=creds["password"],
            ssl_enabled=creds.get("ssl_enabled", False)
        )
        schema_metadata = await introspection_service.introspect_postgres(config)
        return schema_metadata
    except IntrospectionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Scan error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during scan")


@schema_router.post("/introspect", response_model=SchemaUploadResponse)
async def introspect_db_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Introspect AND save workspace database schema (Original automated flow)
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    # 1. Introspect
    try:
        creds = decrypt_credentials(workspace.db_config["encrypted"])
        config = DBReaderConfig(
            host=creds["host"],
            port=creds["port"],
            database=creds["database"],
            username=creds["username"],
            password=creds["password"],
            ssl_enabled=creds.get("ssl_enabled", False)
        )
        schema_metadata = await introspection_service.introspect_postgres(config)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 2. Update Records
    try:
        user_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        user_result = await db.execute(select(User).where(User.keycloak_id == user_id))
        user = user_result.scalar_one()
    except Exception:
        user_result = await db.execute(select(User).where(User.workspace_id == workspace.id))
        user = user_result.scalars().first()
    
    new_version = workspace.schema_version + 1
    workspace.schema_metadata = schema_metadata
    workspace.schema_version = new_version
    
    schema_version = WorkspaceSchemaVersion(
        workspace_id=workspace.id,
        version=new_version,
        schema_metadata=schema_metadata,
        uploaded_by=user.id if user else None,
        upload_source="introspection",
        validation_status="valid",
        is_active=True
    )
    
    db.add(schema_version)
    await db.commit()
    
    return SchemaUploadResponse(
        version=new_version,
        tables_count=len(schema_metadata["tables"]),
        views_count=len(schema_metadata.get("views", {})),
        uploaded_at=datetime.datetime.now().isoformat()
    )


@schema_router.get("/current")
async def get_current_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get current schema metadata"""
    
    if not current_user.workspace_id:
        return {"version": 0, "schema_metadata": {"tables": {}}}
    
    # Platform admin access bypass
    # We allow slugs or UUIDs here
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    return {
        "version": workspace.schema_version,
        "schema_metadata": workspace.schema_metadata
    }

class ManualSchemaUpdate(BaseModel):
    schema_metadata: dict


# ─────────────────────────────────────────────────────────────
# FK Relationship Management
# ─────────────────────────────────────────────────────────────

class RelationshipCreate(BaseModel):
    from_table: str
    from_column: str
    to_table: str
    to_column: str
    join_note: str = ""


class RelationshipItem(BaseModel):
    from_table: str
    from_column: str
    to_table: str
    to_column: str
    source: str          # "introspected" or "user_defined"
    join_note: str = ""


@schema_router.get("/relationships")
async def list_relationships(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Return all FK relationships visible in the current schema metadata.
    Combines auto-detected (introspected) FKs with user-defined ones.
    """
    if not current_user.workspace_id:
        return {"relationships": []}

    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    metadata = workspace.schema_metadata or {}
    tables = metadata.get("tables", {})
    user_rels: list = metadata.get("_user_relationships", [])

    # Build set of user-defined keys to mark source correctly
    user_keys = {(r["from_table"], r["from_column"]) for r in user_rels}

    results: list[dict] = []

    # 1. Auto-detected FK columns from introspection
    for table_name, table_info in tables.items():
        for col_name, col_info in table_info.get("columns", {}).items():
            if not isinstance(col_info, dict):
                continue
            fk = col_info.get("foreign_key", {})
            if fk.get("is_fk") and fk.get("target_table"):
                key = (table_name, col_name)
                source = "user_defined" if key in user_keys else "introspected"
                results.append({
                    "from_table": table_name,
                    "from_column": col_name,
                    "to_table": fk["target_table"],
                    "to_column": fk.get("target_column", "id"),
                    "source": source,
                    "join_note": ""
                })

    # 2. User-defined relationships not already covered by column FK scan above
    covered_keys = {(r["from_table"], r["from_column"]) for r in results}
    for rel in user_rels:
        key = (rel["from_table"], rel["from_column"])
        if key not in covered_keys:
            results.append({
                "from_table": rel["from_table"],
                "from_column": rel["from_column"],
                "to_table": rel["to_table"],
                "to_column": rel["to_column"],
                "source": "user_defined",
                "join_note": rel.get("join_note", "")
            })

    return {"relationships": results}


@schema_router.post("/relationships")
async def add_relationship(
    request: RelationshipCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Add a user-defined FK relationship to the schema metadata.
    Stored in schema_metadata._user_relationships so the LLM schema
    summary builder includes it as a join hint.
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")

    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)

    metadata = dict(workspace.schema_metadata or {})
    tables = metadata.get("tables", {})

    # Validate tables exist
    if request.from_table not in tables:
        raise HTTPException(status_code=400, detail=f"Table '{request.from_table}' not found in schema")
    if request.to_table not in tables:
        raise HTTPException(status_code=400, detail=f"Table '{request.to_table}' not found in schema")
    if request.to_column not in tables[request.to_table].get("columns", {}):
        raise HTTPException(status_code=400, detail=f"Column '{request.to_column}' not found in table '{request.to_table}'")

    # Prevent duplicates
    user_rels: list = list(metadata.get("_user_relationships", []))
    for r in user_rels:
        if r["from_table"] == request.from_table and r["from_column"] == request.from_column:
            raise HTTPException(status_code=400, detail=f"Relationship from '{request.from_table}.{request.from_column}' already exists")

    # Store in _user_relationships
    new_rel = {
        "from_table": request.from_table,
        "from_column": request.from_column,
        "to_table": request.to_table,
        "to_column": request.to_column,
        "join_note": request.join_note,
        "created_at": datetime.datetime.utcnow().isoformat()
    }
    user_rels.append(new_rel)
    metadata["_user_relationships"] = user_rels

    # Also write into the column's foreign_key if the column exists
    from_cols = tables.get(request.from_table, {}).get("columns", {})
    if request.from_column in from_cols:
        col = dict(from_cols[request.from_column])
        col["foreign_key"] = {
            "is_fk": True,
            "target_table": request.to_table,
            "target_column": request.to_column,
            "user_defined": True
        }
        tables[request.from_table]["columns"][request.from_column] = col
        metadata["tables"] = tables

    workspace.schema_metadata = metadata
    flag_modified(workspace, "schema_metadata")
    # Touch schema_version to invalidate caches
    workspace.schema_version = (workspace.schema_version or 1) + 1
    await db.commit()

    logger.info(f"User-defined relationship added: {request.from_table}.{request.from_column} → {request.to_table}.{request.to_column}")
    return {"status": "ok", "relationship": new_rel}


@schema_router.delete("/relationships/{from_table}/{from_column}")
async def delete_relationship(
    from_table: str,
    from_column: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Delete a user-defined FK relationship from schema metadata.
    Only user-defined relationships can be deleted (not introspected ones).
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")

    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)

    metadata = dict(workspace.schema_metadata or {})
    user_rels: list = list(metadata.get("_user_relationships", []))

    original_count = len(user_rels)
    user_rels = [r for r in user_rels if not (r["from_table"] == from_table and r["from_column"] == from_column)]

    if len(user_rels) == original_count:
        raise HTTPException(status_code=404, detail="User-defined relationship not found (introspected FKs cannot be deleted)")

    metadata["_user_relationships"] = user_rels

    # Also clear the foreign_key in the column if it was user_defined
    tables = metadata.get("tables", {})
    col_info = tables.get(from_table, {}).get("columns", {}).get(from_column)
    if isinstance(col_info, dict) and col_info.get("foreign_key", {}).get("user_defined"):
        col_info["foreign_key"] = {"is_fk": False, "target_table": None, "target_column": None, "user_defined": False}
        tables[from_table]["columns"][from_column] = col_info
        metadata["tables"] = tables

    workspace.schema_metadata = metadata
    flag_modified(workspace, "schema_metadata")
    workspace.schema_version = (workspace.schema_version or 1) + 1
    await db.commit()

    logger.info(f"User-defined relationship deleted: {from_table}.{from_column}")
    return {"status": "ok"}


@schema_router.post("/manual", response_model=SchemaUploadResponse)
async def manual_schema_update(
    request: ManualSchemaUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Manually update workspace schema metadata (JSON paste)
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    # Validation: Ensure it has 'tables' key
    if "tables" not in request.schema_metadata:
         raise HTTPException(status_code=400, detail="Invalid schema format. Must contain 'tables' root key.")

    # Get user for auditing
    try:
        user_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        user_result = await db.execute(select(User).where(User.keycloak_id == user_id))
        user = user_result.scalar_one()
    except Exception:
        user_result = await db.execute(select(User).where(User.workspace_id == workspace.id))
        user = user_result.scalars().first()
    
    new_version = workspace.schema_version + 1
    workspace.schema_metadata = request.schema_metadata
    workspace.schema_version = new_version
    
    schema_version = WorkspaceSchemaVersion(
        workspace_id=workspace.id,
        version=new_version,
        schema_metadata=request.schema_metadata,
        uploaded_by=user.id if user else None,
        upload_source="manual_upload",
        validation_status="valid",
        is_active=True
    )
    
    db.add(schema_version)
    await db.commit()
    
    return SchemaUploadResponse(
        version=new_version,
        tables_count=len(request.schema_metadata["tables"]),
        views_count=len(request.schema_metadata.get("views", {})),
        uploaded_at=datetime.datetime.now().isoformat()
    )


@schema_router.post("/create-view")
async def create_custom_view(
    request: CreateViewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Create a custom view from selected tables to bypass FK constraints.
    Maximum 7 views allowed per workspace.
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    # Get existing schema metadata
    schema_metadata = workspace.schema_metadata or {"tables": {}, "views": {}}
    
    # Check if view already exists
    if request.view_name in schema_metadata.get("views", {}):
        raise HTTPException(status_code=400, detail=f"View '{request.view_name}' already exists")
    
    # Check maximum number of views (7)
    current_views = len(schema_metadata.get("views", {}))
    if current_views >= 7:
        raise HTTPException(status_code=400, detail="Maximum of 7 custom views reached")
    
    # Validate view name (basic validation to prevent SQL injection)
    import re
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', request.view_name):
        raise HTTPException(status_code=400, detail="Invalid view name. Use alphanumeric characters and underscores only, starting with a letter or underscore.")
    
    # Validate view definition (basic validation)
    view_def_upper = request.view_definition.strip().upper()
    if not view_def_upper.startswith("CREATE VIEW") and not view_def_upper.startswith("CREATE OR REPLACE VIEW"):
        raise HTTPException(status_code=400, detail="View definition must start with 'CREATE VIEW' or 'CREATE OR REPLACE VIEW'")
    
    # Add the new view to the schema metadata
    if "views" not in schema_metadata:
        schema_metadata["views"] = {}
    
    schema_metadata["views"][request.view_name] = {
        "description": request.description,
        "columns": {},  # Will be populated by introspection if needed
        "view_definition": request.view_definition
    }
    
    # Update workspace schema
    new_version = workspace.schema_version + 1
    workspace.schema_metadata = schema_metadata
    workspace.schema_version = new_version
    
    # Create schema version record
    try:
        user_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        user_result = await db.execute(select(User).where(User.keycloak_id == user_id))
        user = user_result.scalar_one()
    except Exception:
        user_result = await db.execute(select(User).where(User.workspace_id == workspace.id))
        user = user_result.scalars().first()
    
    schema_version = WorkspaceSchemaVersion(
        workspace_id=workspace.id,
        version=new_version,
        schema_metadata=schema_metadata,
        uploaded_by=user.id if user else None,
        upload_source="manual_view_creation",
        validation_status="valid",
        is_active=True
    )
    
    db.add(schema_version)
    await db.commit()
    
    return {
        "status": "success",
        "view_name": request.view_name,
        "version": new_version,
        "message": f"View '{request.view_name}' created successfully"
    }


@schema_router.get("/db-views")
async def get_db_views(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Fetch views that exist in the configured database without saving.
    Returns views discovered from the actual DB connection.
    """
    if not current_user.workspace_id:
        return {"views": {}}

    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)

    if not workspace.db_config or "encrypted" not in workspace.db_config:
        return {"views": {}}

    try:
        creds = decrypt_credentials(workspace.db_config["encrypted"])
        config = DBReaderConfig(
            host=creds["host"],
            port=creds["port"],
            database=creds["database"],
            username=creds["username"],
            password=creds["password"],
            ssl_enabled=creds.get("ssl_enabled", False)
        )
        schema_metadata = await introspection_service.introspect_postgres(config)
        return {"views": schema_metadata.get("views", {})}
    except IntrospectionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"DB views fetch error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch database views")
