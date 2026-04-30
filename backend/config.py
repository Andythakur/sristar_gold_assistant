"""
SriStar Gold Assistant - Configuration Settings
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application configuration settings."""
    
    # App Configuration
    app_name: str = Field(default="SriStar Gold Assistant", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=True, env="DEBUG")
    
    # Database Configuration
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/sristar_db",
        env="DATABASE_URL"
    )
    database_pool_size: int = Field(default=10, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, env="DATABASE_MAX_OVERFLOW")
    
    # Redis Cache
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    
    # Azure OpenAI
    azure_openai_endpoint: Optional[str] = Field(default=None, env="AZURE_OPENAI_ENDPOINT")
    azure_openai_api_key: Optional[str] = Field(default=None, env="AZURE_OPENAI_API_KEY")
    azure_openai_deployment_name: str = Field(default="gpt-4", env="AZURE_OPENAI_DEPLOYMENT_NAME")
    
    # Vector Database (Pinecone)
    pinecone_api_key: Optional[str] = Field(default=None, env="PINECONE_API_KEY")
    pinecone_environment: str = Field(default="us-west4", env="PINECONE_ENVIRONMENT")
    pinecone_index_name: str = Field(default="sristar-faqs", env="PINECONE_INDEX_NAME")
    
    # Chroma (Local Vector DB)
    chroma_persist_directory: str = Field(default="./chroma_data", env="CHROMA_PERSIST_DIRECTORY")
    
    # Security
    secret_key: str = Field(default="your-secret-key-min-32-characters-long", env="SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expiration_minutes: int = Field(default=60, env="JWT_EXPIRATION_MINUTES")
    
    # OTP Configuration
    otp_secret_key: str = Field(default="your-otp-secret-key", env="OTP_SECRET_KEY")
    otp_expiry_minutes: int = Field(default=10, env="OTP_EXPIRY_MINUTES")
    
    # Encryption Key (32 bytes for AES-256)
    encryption_key: str = Field(default="your-32-byte-encryption-key-here", env="ENCRYPTION_KEY")
    
    # Admin Configuration
    admin_username: str = Field(default="admin", env="ADMIN_USERNAME")
    admin_password_hash: str = Field(default="", env="ADMIN_PASSWORD_HASH")
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, env="RATE_LIMIT_WINDOW_SECONDS")
    
    # External Services
    gold_rate_api_key: str = Field(default="", env="GOLD_RATE_API_KEY")
    gold_rate_source: str = Field(default="manual", env="GOLD_RATE_SOURCE")
    
    # WhatsApp (Future)
    whatsapp_token: str = Field(default="", env="WHATSAPP_TOKEN")
    whatsapp_phone_id: str = Field(default="", env="WHATSAPP_PHONE_ID")
    
    # Analytics
    langsmith_api_key: str = Field(default="", env="LANGSMITH_API_KEY")
    langsmith_project: str = Field(default="sristar-gold", env="LANGSMITH_PROJECT")
    
    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8501"],
        env="CORS_ORIGINS"
    )
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="app.log", env="LOG_FILE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"
    
    @property
    def use_azure_openai(self) -> bool:
        """Check if using Azure OpenAI."""
        return bool(self.azure_openai_endpoint and self.azure_openai_api_key)
    
    @property
    def use_pinecone(self) -> bool:
        """Check if using Pinecone."""
        return bool(self.pinecone_api_key)


# Create settings instance
settings = Settings()
