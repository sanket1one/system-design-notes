# pyrefly: ignore [missing-import]
from celery import Celery
# pyrefly: ignore [missing-import]
from kombu import Exchange, Queue
from app.core.config import settings
celery_client = Celery(
    "fastapi_celery_client",
    broker=str(settings.CELERY_BROKER_URL),
    backend=str(settings.CELERY_RESULT_BACKEND),
)

# Declare the Exchange & Queues (matching the worker exactly)
dlx = Exchange("dlx", type="direct")
ocr_dlq = Queue("ocr_dlq", exchange=dlx, routing_key="ocr_dlq")
llm_dlq = Queue("llm_dlq", exchange=dlx, routing_key="llm_dlq")

celery_client.conf.task_queues = {
    # normal queue
    Queue(
        "ocr_queue",
        exchange=Exchange("ocr_exchange", type="direct"),
        routing_key="ocr",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "ocr_dlq",
        },
    ),
    Queue(
        "llm_queue",
        exchange=Exchange("llm_exchange", type="direct"),
        routing_key="llm",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "llm_dlq",
        },
    ),
    # deal-letter-queue
    ocr_dlq,
    llm_dlq
}




# 2. Production Optimization Configurations
celery_client.conf.update(
    # Ensure tasks are safely acknowledged only AFTER they finish executing
    task_acks_late=True,
    
    # Drop tasks if they've sat unpicked in the queue for too long (e.g., 1 hour)
    task_time_limit=3600,
    
    # Set standard serialization format
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
)

# 3. Strict Routing Table (Mapping String Names to RabbitMQ Queues)
celery_client.conf.task_routes = {
    "tasks.ocr.process_document": {"queue": "ocr_queue"},
    "tasks.llm.generate_summary": {"queue": "llm_queue"},
}