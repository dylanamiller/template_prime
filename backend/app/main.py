from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.security import HTTPBearer
import uvicorn
from dotenv import load_dotenv
from app.core.config import settings
from app.core.database import create_tables, seed_default_plans
from app.api.v1 import auth, payments, contact
from app.middleware.security import (
    rate_limit_middleware,
    security_validation_middleware,
    add_security_headers
)

load_dotenv()

app = FastAPI(
    title="SaaS Template API",
    description="FastAPI backend template with authentication, payments, and subscription management",
    version="0.1.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

@app.on_event("startup")
async def startup_event():
    """Initialize database tables and seed default data on startup."""
    # Validate SECRET_KEY is properly configured for production
    if "CHANGE-ME" in settings.SECRET_KEY:
        if settings.is_production():
            raise RuntimeError(
                "SECRET_KEY must be set in .env for production. "
                "Generate one with: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
            )
    create_tables()
    seed_default_plans()

security = HTTPBearer()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "Origin", "X-Requested-With"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# Security middleware (order matters - applied in reverse order)
app.middleware("http")(add_security_headers)
app.middleware("http")(rate_limit_middleware)
app.middleware("http")(security_validation_middleware)

@app.get("/")
async def root():
    return {"message": "SaaS Template API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}

app.include_router(auth.router, prefix=settings.API_V1_STR + "/auth", tags=["authentication"])
app.include_router(payments.router, prefix=settings.API_V1_STR + "/payments", tags=["payments"])
app.include_router(contact.router, prefix=settings.API_V1_STR + "/contact", tags=["contact"])

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )