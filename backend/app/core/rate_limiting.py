"""
Production rate limiting for API endpoints.
"""

import time
import logging
from typing import Optional
from fastapi import Request, HTTPException, status
from functools import wraps
import redis
import os
import asyncio

logger = logging.getLogger(__name__)


class RateLimiter:
    """Redis-based rate limiter for API endpoints."""
    
    def __init__(self):
        self.redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        self.redis_client = None
        self._setup_redis()
    
    def _setup_redis(self):
        """Setup Redis connection with fallback to in-memory."""
        try:
            self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
            # Test connection
            self.redis_client.ping()
            logger.info("Redis connected for rate limiting")
        except Exception as e:
            logger.warning(f"Redis connection failed, using in-memory fallback: {e}")
            self.redis_client = None
            self._in_memory_store = {}
    
    def _get_client_id(self, request: Request) -> str:
        """Get unique client identifier for rate limiting."""
        # Try to get user ID from request state (set by auth middleware)
        if hasattr(request.state, 'user') and request.state.user:
            return f"user:{request.state.user.id}"
        
        # Fallback to IP address
        forwarded_for = request.headers.get('X-Forwarded-For')
        if forwarded_for:
            ip = forwarded_for.split(',')[0].strip()
        else:
            ip = request.client.host if request.client else 'unknown'
        
        return f"ip:{ip}"
    
    def _check_rate_limit_redis(self, key: str, limit: int, window: int) -> tuple[bool, int, int]:
        """Check rate limit using Redis."""
        try:
            pipe = self.redis_client.pipeline()
            now = time.time()
            
            # Remove expired entries
            pipe.zremrangebyscore(key, 0, now - window)
            
            # Count current requests
            pipe.zcard(key)
            
            # Add current request
            pipe.zadd(key, {str(now): now})
            
            # Set expiration
            pipe.expire(key, window)
            
            results = pipe.execute()
            
            current_requests = results[1]
            
            if current_requests >= limit:
                # Calculate retry after
                oldest_request = self.redis_client.zrange(key, 0, 0, withscores=True)
                if oldest_request:
                    retry_after = int(window - (now - oldest_request[0][1]))
                    return False, current_requests, max(retry_after, 1)
            
            return True, current_requests + 1, 0
            
        except Exception as e:
            logger.error(f"Redis rate limiting error: {e}")
            # Fallback to allow request
            return True, 0, 0
    
    def _check_rate_limit_memory(self, key: str, limit: int, window: int) -> tuple[bool, int, int]:
        """Check rate limit using in-memory store (fallback)."""
        now = time.time()
        
        if key not in self._in_memory_store:
            self._in_memory_store[key] = []
        
        # Remove expired entries
        self._in_memory_store[key] = [
            timestamp for timestamp in self._in_memory_store[key]
            if now - timestamp < window
        ]
        
        current_requests = len(self._in_memory_store[key])
        
        if current_requests >= limit:
            # Calculate retry after
            oldest_request = min(self._in_memory_store[key])
            retry_after = int(window - (now - oldest_request))
            return False, current_requests, max(retry_after, 1)
        
        # Add current request
        self._in_memory_store[key].append(now)
        return True, current_requests + 1, 0
    
    async def check_rate_limit(self, request: Request, limit: int, window: int = 3600) -> None:
        """Check if request is within rate limit."""
        client_id = self._get_client_id(request)
        endpoint = f"{request.method}:{request.url.path}"
        key = f"rate_limit:{client_id}:{endpoint}"
        
        if self.redis_client:
            allowed, requests, retry_after = self._check_rate_limit_redis(key, limit, window)
        else:
            allowed, requests, retry_after = self._check_rate_limit_memory(key, limit, window)
        
        if not allowed:
            logger.warning(
                f"Rate limit exceeded for {client_id} on {endpoint}",
                extra={
                    "client_id": client_id,
                    "endpoint": endpoint,
                    "requests": requests,
                    "limit": limit,
                    "retry_after": retry_after
                }
            )
            
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={"Retry-After": str(retry_after)}
            )


# Global rate limiter instance
rate_limiter = RateLimiter()


def rate_limit(requests_per_hour: int = 1000):
    """Decorator for rate limiting endpoints."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Find request object in arguments
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            
            if request:
                await rate_limiter.check_rate_limit(request, requests_per_hour)
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
