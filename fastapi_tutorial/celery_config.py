# pyrefly: ignore [missing-import]
from celery import Celery, Task
# pyrefly: ignore [missing-import]
from celery.exceptions import Reject
# pyrefly: ignore [missing-import]
from kombu import Exchange, Queue
from app.core.config import settings

class DLQTask(Task):
    def _update_state_in_db(self, task_id, status, result=None, error=None):
        import asyncio
        from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
        from sqlalchemy.pool import NullPool
        from app.models.task_log import TaskLog
        from sqlalchemy import update
        from app.core.config import settings

        async def _update():
            # Create a fresh engine for this specific asyncio event loop
            engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)
            SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
            
            async with SessionLocal() as session:
                stmt = (
                    update(TaskLog)
                    .where(TaskLog.task_id == task_id)
                    .values(status=status, result=result, error=error)
                )
                await session.execute(stmt)
                await session.commit()
            
            await engine.dispose()
                
        try:
            asyncio.run(_update())
        except Exception as e:
            print(f"Failed to update task state in DB: {e}")

    def __call__(self, *args, **kwargs):
        try:
            # Execute the actual task
            result = super().__call__(*args, **kwargs)
            # Update DB with SUCCESS status and the string representation of result
            self._update_state_in_db(self.request.id, "SUCCESS", result=str(result))
            return result
        except Reject:
            raise
        except Exception as exc:
            # Update DB with FAILED status and error
            self._update_state_in_db(self.request.id, "FAILED", error=str(exc))
            # Re-raise the exception so Celery throws it to DLQ
            raise Reject(exc, requeue=False)

celery_app = Celery(
    settings.app_name,
    broker=str(settings.CELERY_BROKER_URL),
    backend=str(settings.CELERY_RESULT_BACKEND),
    task_cls=DLQTask,
    include=["tasks.ocr", "tasks.llm"]
)

# Shared DLX Exchange
dlx = Exchange("dlx", type="direct")

# DLQs for different queues
default_dlq = Queue("default_dlq", exchange=dlx, routing_key="default_dlq")
io_dlq = Queue("io_dlq", exchange=dlx, routing_key="io_dlq")
ocr_dlq = Queue("ocr_dlq", exchange=dlx, routing_key="ocr_dlq")

celery_app.conf.task_queues = (
    Queue(
        "default_queue",
        exchange=Exchange("default_exchange", type="direct"),
        routing_key="default",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "default_dlq",
        }
    ),
    Queue(
        "io_queue",
        exchange=Exchange("io_exchange", type="direct"),
        routing_key="io",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "io_dlq",
        }
    ),
    Queue(
        "ocr_queue", 
        exchange=Exchange("ocr_exchange", type="direct"),
        routing_key="ocr",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "ocr_dlq",
        }
    ),
    default_dlq,
    io_dlq,
    ocr_dlq,
)

celery_app.conf.update(
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_time_limit=3600,
    result_expires=300,  # Expire task results in Redis after 5 minutes (300 seconds)
)

# Auto-declare all configured queues & exchanges (like DLQs) on startup
@celery_app.on_after_finalize.connect
def setup_queues(sender, **kwargs):
    with sender.connection_or_acquire() as conn:
        with conn.channel() as channel:
            for queue in sender.conf.task_queues:
                queue(channel).declare()

# Unified Routing Table
celery_app.conf.task_routes = {
    "tasks.ocr.process_document": {"queue": "ocr_queue"},
    "tasks.llm.generate_summary": {"queue": "io_queue"},
    # Fallback to default queue for everything else
}

celery_app.conf.task_default_queue = "default_queue"
