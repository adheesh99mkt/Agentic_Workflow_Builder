"""
Configuration management for AI Platform
Loads settings from environment variables
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment"""
    
    # Application
    app_name: str = "AI Platform"
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=True, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Server
    backend_host: str = Field(default="0.0.0.0", env="BACKEND_HOST")
    backend_port: int = Field(default=8000, env="BACKEND_PORT")
    
    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    
    # Keycloak
    keycloak_url: str = Field(..., env="KEYCLOAK_URL")
    keycloak_realm: str = Field(default="ai-platform", env="KEYCLOAK_REALM")
    keycloak_client_id: str = Field(default="backend-client", env="KEYCLOAK_CLIENT_ID")
    keycloak_client_secret: str = Field(..., env="KEYCLOAK_CLIENT_SECRET")
    
    # JWT
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # OpenAI
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    
    # Security
    encryption_key: str = Field(..., env="ENCRYPTION_KEY")
    
    # Query Execution Limits
    max_query_timeout_seconds: int = Field(default=30, env="MAX_QUERY_TIMEOUT_SECONDS")
    max_query_rows: int = Field(default=10000, env="MAX_QUERY_ROWS")
    max_preview_rows: int = Field(default=5, env="MAX_PREVIEW_ROWS")
    max_sql_retries: int = Field(default=3, env="MAX_SQL_RETRIES")
    
    # Redis (Optional)
    redis_url: Optional[str] = Field(default=None, env="REDIS_URL")
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    model_config = {
        "env_file": "../.env",
        "case_sensitive": False,
        "extra": "ignore"  # Allow extra fields in .env
    }


# Global settings instance
settings = Settings()
