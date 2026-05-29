from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import RedisDsn, AmqpDsn

class WorkerSettings(BaseSettings):
    # 1. System Identity
    SERVICE_NAME: str = "worker-ocr-service"
    ENVIRONMENT: str = "production"

    # 2. Infrastructure Brokers (Validated using Pydantic Types)
    CELERY_BROKER_URL: AmqpDsn = "amqp://guest:guest@rabbitmq:5672//"
    CELERY_RESULT_BACKEND: RedisDsn = "redis://redis:6379/0"

    # 3. Domain Specific Configurations (e.g., File storage or Model locations)
    STORAGE_BASE_PATH: str = "/data/shared_files"
    TESSERACT_CMD_PATH: str = "/usr/bin/tesseract"

    # Pydantic V2 Configuration configuration
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_ignore_empty=True, 
        extra="ignore"
    )

# Instantiate a singleton to be imported across the app
settings = WorkerSettings()