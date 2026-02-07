"""
DB Credentials Encryption Service
Encrypts/decrypts database credentials using Fernet (symmetric encryption)
"""

from cryptography.fernet import Fernet
from config import settings
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class CredentialsEncryption:
    """
    Encrypts and decrypts database credentials
    Uses Fernet (symmetric encryption) with key from environment
    """
    
    def __init__(self):
        # Encryption key must be 32 url-safe base64-encoded bytes
        # Generated with: Fernet.generate_key()
        self.cipher = Fernet(settings.encryption_key.encode())
    
    def encrypt_db_config(self, db_config: Dict[str, Any]) -> str:
        """
        Encrypt database configuration
        
        Args:
            db_config: Dictionary with db credentials
                {
                    "host": "localhost",
                    "port": 5432,
                    "database": "mydb",
                    "username": "user",
                    "password": "secret",
                    ...
                }
        
        Returns:
            Encrypted string (base64 encoded)
        """
        try:
            # Convert dict to JSON string
            json_str = json.dumps(db_config)
            
            # Encrypt
            encrypted_bytes = self.cipher.encrypt(json_str.encode())
            
            # Return as string
            return encrypted_bytes.decode()
            
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise ValueError(f"Failed to encrypt credentials: {str(e)}")
    
    def decrypt_db_config(self, encrypted_config: str) -> Dict[str, Any]:
        """
        Decrypt database configuration
        
        Args:
            encrypted_config: Encrypted string from database
        
        Returns:
            Dictionary with decrypted credentials
        """
        try:
            # Decrypt
            decrypted_bytes = self.cipher.decrypt(encrypted_config.encode())
            
            # Parse JSON
            json_str = decrypted_bytes.decode()
            db_config = json.loads(json_str)
            
            return db_config
            
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise ValueError(f"Failed to decrypt credentials: {str(e)}")
    
    def rotate_encryption(self, old_encrypted: str, new_key: str) -> str:
        """
        Rotate encryption key
        Decrypt with old key, encrypt with new key
        
        Args:
            old_encrypted: Config encrypted with old key
            new_key: New encryption key
        
        Returns:
            Config encrypted with new key
        """
        # Decrypt with current key
        db_config = self.decrypt_db_config(old_encrypted)
        
        # Create new cipher with new key
        new_cipher = Fernet(new_key.encode())
        
        # Encrypt with new key
        json_str = json.dumps(db_config)
        encrypted_bytes = new_cipher.encrypt(json_str.encode())
        
        return encrypted_bytes.decode()


# Global instance
credentials_encryption = CredentialsEncryption()


def encrypt_credentials(db_config: Dict[str, Any]) -> str:
    """Helper function to encrypt credentials"""
    return credentials_encryption.encrypt_db_config(db_config)


def decrypt_credentials(encrypted_config: str) -> Dict[str, Any]:
    """Helper function to decrypt credentials"""
    return credentials_encryption.decrypt_db_config(encrypted_config)
