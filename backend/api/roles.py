from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
import uuid

from database import get_db, set_tenant_context
from models import Role, User, UserRole
from middleware.auth import get_current_user, require_any_role, TokenData

router = APIRouter()

class RoleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    permissions: List[str]

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    permissions: Optional[List[str]] = None

class RoleResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    permissions: List[str]
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[RoleResponse])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    result = await db.execute(select(Role).where(Role.tenant_id == tenant_id))
    return result.scalars().all()

@router.post("/", response_model=RoleResponse)
async def create_role(
    role_in: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    
    new_role = Role(
        tenant_id=tenant_id,
        name=role_in.name,
        description=role_in.description,
        permissions=role_in.permissions
    )
    db.add(new_role)
    await db.commit()
    await db.refresh(new_role)
    return new_role

@router.patch("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: uuid.UUID,
    role_in: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    
    result = await db.execute(select(Role).where(Role.id == role_id, Role.tenant_id == tenant_id))
    role = result.scalar_one_or_none()
    
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    if role_in.name is not None:
        role.name = role_in.name
    if role_in.description is not None:
        role.description = role_in.description
    if role_in.permissions is not None:
        role.permissions = role_in.permissions
        
    await db.commit()
    await db.refresh(role)
    return role

@router.delete("/{role_id}")
async def delete_role(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    
    result = await db.execute(select(Role).where(Role.id == role_id, Role.tenant_id == tenant_id))
    role = result.scalar_one_or_none()
    
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
        
    await db.delete(role)
    await db.commit()
    return {"status": "success"}
