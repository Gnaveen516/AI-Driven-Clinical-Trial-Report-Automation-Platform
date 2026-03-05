"""
Core configuration module for Clinical Trial Automation Platform.
Manages environment variables and application settings.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings loaded from environment variables."""
    
    # Application Settings
    APP_NAME: str = "Clinical Trial Report Automation Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # LLM Configuration
    GROQ_API_KEY: Optional[str] = None
    LLM_MODEL: str = "groq:llama-3.3-70b-versatile"
    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_TOKENS: int = 2000
    
    # File Storage
    UPLOAD_DIR: str = "data/uploads"
    REPORT_DIR: str = "data/reports"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance to avoid repeated file reads.
    
    Returns:
        Settings: Application configuration object
    """
    return Settings()
