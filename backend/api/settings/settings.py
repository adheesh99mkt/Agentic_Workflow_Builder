"""
Settings API endpoints
Handles user settings, account preferences, and application configurations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.middleware.auth import get_current_user, require_permission
from backend.models import User

settings_router = APIRouter(prefix="/settings", tags=["settings"])

@settings_router.get("", response_model=dict)
async def get_settings_overview(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get settings overview page - main settings landing page
    """
    # Check permission
    require_permission("settings.read")(current_user)
    
    return {
        "message": "Settings overview",
        "available_sections": [
            "account",
            "security", 
            "notifications",
            "preferences"
        ]
    }

@settings_router.get("/account", response_model=dict)
async def get_account_settings(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get account settings
    """
    require_permission("account.manage")(current_user)
    
    return {
        "user_id": current_user["user_id"],
        "email": current_user["email"],
        "name": current_user.get("name"),
        "created_at": current_user.get("created_at"),
        "settings": {
            "profile_completed": True,
            "email_verified": current_user.get("email_verified", False)
        }
    }

@settings_router.put("/account", response_model=dict)
async def update_account_settings(
    account_data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update account settings
    """
    require_permission("account.manage")(current_user)
    
    # In a real implementation, this would update user data in the database
    return {
        "message": "Account settings updated successfully",
        "updated_fields": list(account_data.keys())
    }

@settings_router.get("/security", response_model=dict)
async def get_security_settings(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get security settings
    """
    require_permission("security.manage")(current_user)
    
    return {
        "two_factor_enabled": False,
        "last_password_change": current_user.get("password_updated_at"),
        "active_sessions": 1,
        "trusted_devices": [],
        "security_questions_set": False
    }

@settings_router.get("/notifications", response_model=dict)
async def get_notification_settings(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get notification settings
    """
    require_permission("notification.manage")(current_user)
    
    return {
        "email_notifications": {
            "marketing_emails": True,
            "product_updates": True,
            "security_alerts": True
        },
        "push_notifications": {
            "enabled": True,
            "schedule": "immediate"
        },
        "sms_notifications": {
            "enabled": False
        }
    }

@settings_router.put("/notifications", response_model=dict)
async def update_notification_settings(
    notification_prefs: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update notification settings
    """
    require_permission("notification.manage")(current_user)
    
    return {
        "message": "Notification settings updated successfully",
        "preferences": notification_prefs
    }

@settings_router.get("/preferences", response_model=dict)
async def get_user_preferences(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user preferences
    """
    require_permission("preference.manage")(current_user)
    
    return {
        "theme": "auto",  # light, dark, auto
        "language": "en",
        "timezone": "UTC",
        "date_format": "MM/DD/YYYY",
        "time_format": "12h",
        "dashboard_layout": "default"
    }

@settings_router.put("/preferences", response_model=dict)
async def update_user_preferences(
    preferences: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user preferences
    """
    require_permission("preference.manage")(current_user)
    
    return {
        "message": "User preferences updated successfully",
        "updated_preferences": preferences
    }