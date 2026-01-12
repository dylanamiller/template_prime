import time
from collections import defaultdict, deque
from typing import Dict, Deque
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import asyncio
from datetime import datetime, timedelta


class RateLimiter:
    """Simple in-memory rate limiter using sliding window."""
    
    def __init__(self):
        self.requests: Dict[str, Deque[float]] = defaultdict(deque)
        self.lock = asyncio.Lock()
    
    async def is_allowed(self, key: str, max_requests: int, window_seconds: int) -> bool:
        """Check if request is allowed based on rate limits."""
        async with self.lock:
            now = time.time()
            window_start = now - window_seconds
            
            # Clean old requests
            while self.requests[key] and self.requests[key][0] < window_start:
                self.requests[key].popleft()
            
            # Check if under limit
            if len(self.requests[key]) < max_requests:
                self.requests[key].append(now)
                return True
            
            return False


# Global rate limiter instance
rate_limiter = RateLimiter()


async def rate_limit_middleware(request: Request, call_next):
    """Rate limiting middleware for API endpoints."""
    
    # Get client IP
    client_ip = request.client.host
    
    # Different limits for different endpoints
    path = request.url.path
    
    # Authentication endpoints - stricter limits
    if path.startswith("/api/v1/auth/login"):
        allowed = await rate_limiter.is_allowed(f"login:{client_ip}", 5, 300)  # 5 per 5 minutes
        if not allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many login attempts. Please try again later."}
            )
    
    elif path.startswith("/api/v1/auth/register"):
        allowed = await rate_limiter.is_allowed(f"register:{client_ip}", 3, 300)  # 3 per 5 minutes
        if not allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many registration attempts. Please try again later."}
            )
    
    # Payment endpoints - moderate limits
    elif path.startswith("/api/v1/payments/"):
        allowed = await rate_limiter.is_allowed(f"payments:{client_ip}", 10, 60)  # 10 per minute
        if not allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many payment requests. Please try again later."}
            )
    
    # General API endpoints
    elif path.startswith("/api/"):
        allowed = await rate_limiter.is_allowed(f"api:{client_ip}", 60, 60)  # 60 per minute
        if not allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded. Please try again later."}
            )
    
    response = await call_next(request)
    return response


async def security_validation_middleware(request: Request, call_next):
    """Additional security validation middleware."""

    # Validate content length for POST requests
    if request.method == "POST":
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > 1024 * 1024:  # 1MB limit
            return JSONResponse(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                content={"detail": "Request too large"}
            )

    response = await call_next(request)
    return response


async def add_security_headers(request: Request, call_next):
    """Add additional security headers to responses."""
    response = await call_next(request)
    
    # Add security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    
    # Add HSTS header for HTTPS
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"
    
    # Add Content Security Policy for API responses
    if request.url.path.startswith("/api/"):
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    
    return response


class SecurityConfig:
    """Security configuration constants."""

    # Rate limiting settings
    LOGIN_RATE_LIMIT = (5, 300)  # 5 attempts per 5 minutes
    REGISTER_RATE_LIMIT = (3, 300)  # 3 attempts per 5 minutes
    PAYMENT_RATE_LIMIT = (10, 60)  # 10 attempts per minute
    API_RATE_LIMIT = (60, 60)  # 60 requests per minute

    # Request size limits
    MAX_REQUEST_SIZE = 1024 * 1024  # 1MB