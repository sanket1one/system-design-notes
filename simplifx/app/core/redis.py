import redis.asyncio as redis
from app.core.config import settings

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

async def check_role_permission(user_id: str, required_role: str) -> bool:
    # Example RBAC logic with Redis
    user_role = await redis_client.get(f"user_role:{user_id}")
    return user_role == required_role

async def set_user_role(user_id: str, role: str):
    await redis_client.set(f"user_role:{user_id}", role)
