"""
Simple in-memory rate limiter for API endpoints.
"""
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import HTTPException, Request
from app.config import settings


class RateLimiter:
    """Simple sliding window rate limiter."""

    def __init__(self, requests_per_minute: int = None):
        self.requests_per_minute = requests_per_minute or settings.rate_limit_per_minute
        # Store (count, window_start) for each IP
        self.requests: Dict[str, Tuple[int, datetime]] = defaultdict(lambda: (0, datetime.now()))

    def check_rate_limit(self, request: Request) -> bool:
        """
        Check if request is within rate limit.

        Args:
            request: FastAPI request object

        Returns:
            True if within limit

        Raises:
            HTTPException: If rate limit exceeded
        """
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"

        # Get current window
        now = datetime.now()
        count, window_start = self.requests[client_ip]

        # Check if window expired (1 minute)
        if now - window_start > timedelta(minutes=1):
            # Reset window
            self.requests[client_ip] = (1, now)
            return True

        # Increment counter
        count += 1
        self.requests[client_ip] = (count, window_start)

        # Check limit
        if count > self.requests_per_minute:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Maximum {self.requests_per_minute} requests per minute."
            )

        return True

    async def __call__(self, request: Request):
        """Dependency for FastAPI."""
        return self.check_rate_limit(request)


# Global rate limiter instance
rate_limiter = RateLimiter()
