# pyrefly: ignore [missing-import]
from celery import Celery, Task
# pyrefly: ignore [missing-import]
from celery.exceptions import Reject
# pyrefly: ignore [missing-import]
from kombu import Exchange, Queue
from worker_app.core.config import settings


class DLQTask(Task):
    def __call__(self, *args, **kwargs):
        try:
            return super().__call__(*args, **kwargs)
        except Reject:
            raise
        except Exception as exc:
            # Re-raise the exception so Celery throws it
            raise Reject(exc, requeue=False)

celery_app = Celery(
    settings.SERVICE_NAME,
    broker = str(settings.CELERY_BROKER_URL),
    backend = str(settings.CELERY_RESULT_BACKEND),
    task_cls=DLQTask
)

dlx = Exchange("dlx", type="direct")
ocr_dlq = Queue("ocr_dlq", exchange=dlx, routing_key="ocr_dlq")
llm_dlq = Queue("llm_dlq", exchange=dlx, routing_key="llm_dlq")


celery_app.conf.task_queues = (
    Queue(
        "ocr_queue", 
        exchange=Exchange("ocr_exchange", type="direct"),
        routing_key="ocr",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "ocr_dlq",
        }
    ),
    Queue(
        "llm_queue",
        exchange=Exchange("llm_exchange", type="direct"),
        routing_key="llm",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "llm_dlq",
        }
    ),
    ocr_dlq,
    llm_dlq,
)


celery_app.conf.update(
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
)

# Auto-declare all configured queues & exchanges (like DLQs) on startup
@celery_app.on_after_finalize.connect
def setup_queues(sender, **kwargs):
    with sender.connection_or_acquire() as conn:
        with conn.channel() as channel:
            for queue in sender.conf.task_queues:
                queue(channel).declare()
# CRITICAL: Only import OCR related tasks into this worker instance
celery_app.conf.imports = [
    "worker_app.tasks.ocr_tasks",
]

# CRITICAL: Direct all tasks to the OCR queue (prevents the LLM worker from picking up OCR jobs)
celery_app.conf.task_default_queue = "ocr_queue"