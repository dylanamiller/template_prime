from pydantic_settings import BaseSettings
from typing import Optional, List
import secrets


class Settings(BaseSettings):
    # Project
    PROJECT_NAME: str = "SaaS Template API"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Security - SECRET_KEY must be set in .env for production
    SECRET_KEY: str = "CHANGE-ME-IN-PRODUCTION-" + secrets.token_urlsafe(16)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL: str = "sqlite:///./app.db"
    
    # CORS
    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:5173"]
    
    # Allowed hosts for TrustedHostMiddleware
    # Includes port variants for development; production overrides via .env
    ALLOWED_HOSTS: List[str] = ["localhost", "localhost:8000", "127.0.0.1", "127.0.0.1:8000", "0.0.0.0"]
    
    # Stripe
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None

    # Development
    DEBUG: bool = False
    DEVELOPMENT_MODE: bool = False
    
    # Email (for future use)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    def is_production(self) -> bool:
        return not self.DEBUG and not self.DEVELOPMENT_MODE


settings = Settings()