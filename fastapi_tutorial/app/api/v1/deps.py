from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import List
import jwt as pyjwt
from redis.asyncio import Redis
import time

from app.db.session import get_db
from app.models.user import User
from app.core.config import settings
from app.db.redis import redis_manager
from app.schemas.user import TokenData


# pyrefly: ignore [missing-import]
from sqlalchemy import select
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession

# 1. Defin the OAuth2 scheme
# tokenUrl points to out login endpoint so FastAPI's swagger UI knows where to get the token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
)-> User:
    """ 
        Dependency that decodes the JWT from the Authorization header,
        validates it, and fetches the corresponding User from the database.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        try:
            # Decod the token using our secret key and algorithm
            payload = pyjwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            email: str  = payload.get("sub")

            if email is None:
                raise credentials_exception
            token_data = TokenData(email=email)
        except pyjwt.PyJWTError:
            raise credentials_exception

        # Query database to find the user
        stmt = select(User).where(User.email == token_data.email)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if user is None:
            raise credentials_exception

        return user
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )

async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """ 
        Dependency that checks if the fetched user is active. 
        If not active, raises an HTTPException.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    return current_user


class RoleChecker:
    """
    A reusable dependency class to enforce Role-Based Access Control (RBAC).
    """
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_active_user)) -> User:
        """
        Performs the role check.
        """
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

class RateLimiter:
    """
        A distributed sliding window rate limiter backed by redis.
    """
    def __init__(self, times: int, seconds: int):
        self.times = times
        self.seconds = seconds

    
    async def __call__(self, current_user: User = Depends(get_current_active_user), redis: Redis = Depends(redis_manager.get_redis)) -> User:

        # Unique key for this user in redis
        key = f"rate_limit:{current_user.id}"
        now = time.time()
        clear_before = now - self.seconds

        try:
            # 1. Start a Redis Pipeline for atomic multi-operations
            async with redis.pipeline(transaction=True) as pipe:
                # Remove request odler that our window
                pipe.zremrangebyscore(key, 0, clear_before)
                # Get the count of remaining requests
                pipe.zcard(key)
                # Add the current request
                pipe.zadd(key, {str(now): now})
                # Set a TTL (time-to-live) so inactive keys are cleaned up automatically
                pipe.expire(key, self.seconds)

                # Execute the pipeline
                results = await pipe.execute()
                
            request_count = results[1]

            if request_count > self.times:
                 raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "error": "Rate limit exceeded",
                        "retry_after": int(self.seconds - (now % self.seconds))
                    }
                )
        except HTTPException:
            raise
        except Exception as e:
            # Fallback to "allow" to prevent the rate limiter from blocking traffic if Redis is down
            print(f"Rate limiter error: {e}")

        return current_user