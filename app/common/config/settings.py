"""
Configuration Settings Module

This module centralizes all application configuration using Pydantic Settings.
Environment variables are loaded from .env file and validated.

SCALABILITY NOTE:
- In production, use environment-specific config files or external config management
- Consider using AWS Parameter Store, Azure Key Vault, or HashiCorp Vault for secrets
- Use different configs for dev, staging, and production environments
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application Settings with environment variable support"""
    
    # Application
    app_name: str = "ChatFlow"
    app_version: str = "1.0.0"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # MongoDB
    mongodb_url: str
    mongodb_db_name: str = "chatflow"
    
    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: str = ""
    
    # RabbitMQ
    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672
    rabbitmq_user: str = "guest"
    rabbitmq_password: str = "guest"
    rabbitmq_vhost: str = "/"
    notification_queue: str = "notifications"
    
    # File Upload
    upload_dir: str = "./data/uploads"
    max_file_size: int = 5242880  # 5MB
    allowed_extensions: str = "jpg,jpeg,png,gif,pdf"
    
    # CORS
    cors_origins: str = "http://localhost:3000"
    
    # Logging
    log_level: str = "INFO"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into a list"""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Parse allowed extensions into a list"""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]
    
    @property
    def rabbitmq_url(self) -> str:
        """Construct RabbitMQ connection URL"""
        return f"amqp://{self.rabbitmq_user}:{self.rabbitmq_password}@{self.rabbitmq_host}:{self.rabbitmq_port}{self.rabbitmq_vhost}"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
