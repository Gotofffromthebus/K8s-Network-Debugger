"""
Configuration settings for K8s Network Debugger
"""

from pydantic import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "K8s Network Debugger"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8080
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    
    # Kubernetes
    KUBECONFIG_PATH: Optional[str] = None
    KUBERNETES_NAMESPACE: str = "knd-system"
    
    # Database
    DATABASE_URL: str = "sqlite:///./knd.db"
    REDIS_URL: str = "redis://localhost:6379"
    
    # AI
    OPENAI_API_KEY: Optional[str] = None
    AI_MODEL: str = "gpt-4"
    AI_TEMPERATURE: float = 0.7
    
    # Monitoring
    PROMETHEUS_ENABLED: bool = True
    LOG_LEVEL: str = "INFO"
    
    # Agent
    AGENT_IMAGE: str = "knd/agent:latest"
    AGENT_NAMESPACE: str = "knd-system"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()
