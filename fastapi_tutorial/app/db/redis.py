import redis.asyncio as redis
from app.core.config import settings

class RedisManager:
    def __init__(self):
        self.redis = None

    async def connect(self):
        self.redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=100,  # Limit the number of concurrent connections
        )
    
    async def get_redis(self) -> redis.Redis:
        return self.redis_client

    async def disconnect(self):
        if self.redis_client:
            await self.redis_client.close()

redis_manager = RedisManager()