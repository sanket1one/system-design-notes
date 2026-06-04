from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AmqpDsn, RedisDsn

class Settings(BaseSettings):
    app_name: str = "FastAPI Tutorial"
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost/dbname"
    REDIS_URL: str = "redis://localhost:6379/0"

    # 2. Infrastructure Brokers (Validated using Pydantic Types)
    CELERY_BROKER_URL: AmqpDsn = "amqp://guest:guest@rabbitmq:5672//"
    CELERY_RESULT_BACKEND: RedisDsn = "redis://redis:6379/0"
    
    SECRET_KEY: str = "my-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()