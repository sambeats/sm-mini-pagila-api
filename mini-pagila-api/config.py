from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings."""
    # Environment
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/pagila"
    
    # API
    API_VERSION: str = "v1"
    DEBUG: bool = False
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # JWT
    JWT_SECRET_KEY: str = Field(default="", description="Secret key for JWT tokens")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    
    # DVD Admin
    DVD_ADMIN_TOKEN: Optional[str] = None
    
    # OpenAI/Azure OpenAI Integration
    USE_AZURE_OPENAI: bool = Field(default=True, description="Whether to use Azure OpenAI or regular OpenAI")
    OPENAI_API_KEY: Optional[str] = None
    
    # Azure OpenAI Settings
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_API_VERSION: str = "2025-01-01-preview"
    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_DEPLOYMENT_NAME: str = "gpt-4o"
    
    class Config:
        """Pydantic settings configuration."""
        env_file = ".env"
        case_sensitive = True
        # Allow extra fields from .env file
        extra = "allow"

# Create settings instance
settings = Settings()