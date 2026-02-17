"""
Helper utilities for database operations in the backend
"""

from typing import Dict, Any
from backend.services.developer.encryption import decrypt_credentials
import logging

logger = logging.getLogger(__name__)


def get_decrypted_db_config(db_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get decrypted database configuration
    
    Handles both encrypted and legacy unencrypted configs
    
    Args:
        db_config: Database config from workspace record
    
    Returns:
        Decrypted configuration dictionary
    """
    if not db_config:
        raise ValueError("Database configuration is missing")
    
    # Check if encrypted
    if "encrypted" in db_config:
        try:
            decrypted = decrypt_credentials(db_config["encrypted"])
            logger.debug("Successfully decrypted database credentials")
            return decrypted
        except Exception as e:
            logger.error(f"Failed to decrypt credentials: {e}")
            raise ValueError(f"Failed to decrypt database credentials: {str(e)}")
    else:
        # Legacy unencrypted config
        logger.warning("Using unencrypted database credentials (legacy mode)")
        return db_config
