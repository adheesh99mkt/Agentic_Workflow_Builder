"""
Email Service
Handles email sending for user invitations and notifications
Uses Keycloak's email functionality via manual API calls for reliability
"""

import logging
import json
import urllib.parse
from typing import Optional, List
from ..profile.keycloak_client import keycloak_client_service
from backend.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails via Keycloak"""
    
    def __init__(self):
        self.kc_client = keycloak_client_service
        # Default redirect URI for email links
        self.redirect_uri = settings.client_origin_url or "http://localhost:3000"
        self.client_id = settings.keycloak_frontend_client_id
    
    def _get_admin_connection(self):
        """Helper to get active connection or raise error"""
        if not self.kc_client.admin:
            logger.error("Keycloak admin client not initialized")
            return None
        return self.kc_client.admin.connection

    def _find_user_id_by_email(self, email: str) -> Optional[str]:
        """
        Find user ID by email using standard library method
        """
        if not self.kc_client.admin:
            logger.error("Keycloak admin client not initialized")
            return None
            
        try:
            # Standard library method is much more reliable for searching
            users = self.kc_client.admin.get_users({"email": email, "exact": True})
            
            if users:
                logger.debug(f"Found user ID {users[0]['id']} for email {email}")
                return users[0]['id']
            else:
                logger.warn(f"User {email} not found in Keycloak")
                return None
                
        except Exception as e:
            logger.error(f"Error finding user {email}: {e}")
            return None

    def _send_action_manually(self, user_id: str, actions: List[str], lifespan: int = 43200) -> bool:
        """
        Manually call execute-actions-email API endpoint
        This bypasses keycloak-python library quirks/validation
        """
        conn = self._get_admin_connection()
        if not conn:
            return False
            
        try:
            # Construct query parameters
            query_params = {
                "client_id": self.client_id,
                "redirect_uri": self.redirect_uri,
                "lifespan": lifespan
            }
            query_string = urllib.parse.urlencode(query_params)
            
            # Construct URL (using full URL to be safe)
            path = f"admin/realms/{settings.keycloak_realm}/users/{user_id}/execute-actions-email?{query_string}"
            full_url = f"{settings.keycloak_url}/{path}"
            
            logger.info(f"Sending email action via API: {path}")
            
            # Use raw_put from connection
            response = conn.raw_put(full_url, data=json.dumps(actions))
            
            # Check response (Keycloak returns 204 No Content on success, or 200 OK)
            if response.status_code in [200, 204]:
                return True
            else:
                logger.error(f"Keycloak API Error: {response.status_code} {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send email action manually: {e}")
            import traceback
            traceback.print_exc()
            return False

    async def send_verification_email(self, user_email: str) -> bool:
        """Send email verification to user"""
        user_id = self._find_user_id_by_email(user_email)
        if not user_id:
            logger.warn(f"Cannot send verification email: User {user_email} not found in Keycloak")
            return False
            
        return self._send_action_manually(user_id=user_id, actions=["VERIFY_EMAIL"])

    async def send_invitation_email(self, user_email: str, invited_by: Optional[str] = None) -> bool:
        """Send invitation email (set password + verify email)"""
        user_id = self._find_user_id_by_email(user_email)
        if not user_id:
            logger.warn(f"Cannot send invitation email: User {user_email} not found in Keycloak")
            return False
            
        # For invitations, we want them to set their password and verify their email
        return self._send_action_manually(user_id=user_id, actions=["UPDATE_PASSWORD", "VERIFY_EMAIL"])

    async def send_password_reset_email(self, user_email: str) -> bool:
        """Send password reset email"""
        user_id = self._find_user_id_by_email(user_email)
        if not user_id:
            logger.warn(f"Cannot send password reset email: User {user_email} not found in Keycloak")
            return False
            
        return self._send_action_manually(user_id=user_id, actions=["UPDATE_PASSWORD"])

    async def resend_verification_email(self, user_email: str) -> bool:
        """Resend verification email"""
        user_id = self._find_user_id_by_email(user_email)
        if not user_id:
            return False
        
        try:
            # Explicitly set the required action on the user object first
            self.kc_client.admin.update_user(
                user_id=user_id,
                payload={
                    "requiredActions": ["VERIFY_EMAIL"],
                    "emailVerified": False
                }
            )
        except Exception as e:
            logger.warn(f"Failed to set required action on user {user_email}: {e}")
            
        return self._send_action_manually(user_id=user_id, actions=["VERIFY_EMAIL"])

# Export instance
email_service = EmailService()
