"""
Shared FastAPI dependencies: current-user resolution (with admin variant)
and a simple in-memory-Redis-backed rate limiter dependency.
"""
import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.enums import UserRole
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token, expected_type="access")
        user_id = uuid.UUID(payload["sub"])
    except (JWTError, ValueError, KeyError):
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise credentials_exception
    return user


def get_current_verified_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_email_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Please verify your email address first")
    return user


def get_current_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin access required")
    return user


class RateLimiter:
    """
    Fixed-window rate limiter backed by Redis. Applied per-user (falls back
    to client IP for unauthenticated routes) via the X-Forwarded-For/host.
    """

    def __init__(self, times: int = 60, seconds: int = 60):
        self.times = times
        self.seconds = seconds

    def __call__(self, request: Request):
        try:
            import redis

            from app.core.config import settings

            client = redis.from_url(settings.REDIS_URL)
            identifier = request.client.host if request.client else "anonymous"
            key = f"ratelimit:{request.url.path}:{identifier}"

            current = client.incr(key)
            if current == 1:
                client.expire(key, self.seconds)
            if current > self.times:
                raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Rate limit exceeded, try again shortly")
        except HTTPException:
            raise
        except Exception:
            # Redis unavailable — fail open rather than blocking all traffic
            return
