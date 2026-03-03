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
    keycloak_backend_client_id: str = Field(default="backend-client", env="KEYCLOAK_BACKEND_CLIENT_ID")
    keycloak_frontend_client_id: str = Field(default="frontend-client", env="KEYCLOAK_FRONTEND_CLIENT_ID")
    keycloak_client_secret: str = Field(..., env="KEYCLOAK_CLIENT_SECRET")

    
    # Keycloak Admin (For creating users)
    keycloak_admin_user: str = Field(default="admin", env="KEYCLOAK_ADMIN_USER")
    keycloak_admin_password: str = Field(..., env="KEYCLOAK_ADMIN_PASSWORD")

    # Legacy alias or if user sets KEYCLOAK_CLIENT_ID
    @property
    def keycloak_client_id(self):
        return self.keycloak_backend_client_id
    
    # JWT
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # OpenAI / LiteLLM
    openai_api_key: str = Field(default="placeholder", env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    # If set, all AI calls route through the LiteLLM proxy instead of direct OpenAI
    litellm_proxy_url: Optional[str] = Field(default=None, env="LITELLM_PROXY_URL")
    litellm_master_key: Optional[str] = Field(default=None, env="LITELLM_MASTER_KEY")
    
    # Security
    encryption_key: str = Field(..., env="ENCRYPTION_KEY")
    
    # Query Execution Limits
    max_query_timeout_seconds: int = Field(default=30, env="MAX_QUERY_TIMEOUT_SECONDS")
    max_query_rows: int = Field(default=10000, env="MAX_QUERY_ROWS")
    max_preview_rows: int = Field(default=5, env="MAX_PREVIEW_ROWS")
    max_sql_retries: int = Field(default=3, env="MAX_SQL_RETRIES")
    
    # Redis (Optional)
    redis_url: Optional[str] = Field(default=None, env="REDIS_URL")

    # ICAP MCP Services
    icap_mcp_url: str = Field(default="http://localhost:8001", env="ICAP_MCP_URL")
    icap_postgres_mcp_url: str = Field(default="http://localhost:8090/api.mcp/sse", env="ICAP_POSTGRES_MCP_URL")

    # CORS
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://localhost:8081",   # Keycloak login page fetches /api/v1/theme/public-vars
        "http://127.0.0.1:8081",
    ]
    
    # Client Origin URL (for Redirects)
    client_origin_url: str = Field(default="http://localhost:5173", env="CLIENT_ORIGIN_URL")
    
    model_config = {
    "env_file": ".env",
    "case_sensitive": False,
    "extra": "ignore"
}



# Global settings instance
settings = Settings()
