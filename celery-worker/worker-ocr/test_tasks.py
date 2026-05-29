import time
# pyrefly: ignore [missing-import]
from celery import Celery
import os

# Connect to the broker using the same environment variables the worker uses
broker_url = os.getenv("CELERY_BROKER_URL", "amqp://guest:guest@host.docker.internal:5672//")
backend_url = os.getenv("CELERY_RESULT_BACKEND", "redis://host.docker.internal:6379/0")

# If running on host (not inside a Docker container), map host.docker.internal to localhost
if not os.path.exists('/.dockerenv'):
    if "host.docker.internal" in broker_url:
        broker_url = broker_url.replace("host.docker.internal", "localhost")
    if "host.docker.internal" in backend_url:
        backend_url = backend_url.replace("host.docker.internal", "localhost")

# pyrefly: ignore [missing-import]
from kombu import Connection, Exchange, Queue

test_app = Celery("test_client", broker=broker_url, backend=backend_url)

# Define matching queue topology to prevent RabbitMQ declaration conflicts
dlx = Exchange("dlx", type="direct")
ocr_dlq = Queue("ocr_dlq", exchange=dlx, routing_key="ocr_dlq")
llm_dlq = Queue("llm_dlq", exchange=dlx, routing_key="llm_dlq")

test_app.conf.task_queues = (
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

def run_tests():
    print("🚀 Sending OCR Task to 'ocr_queue'...")
    ocr_job = test_app.send_task(
        "task.ocr.process_document",
        args=["document_123.pdf"],
        queue="ocr_queue"
    )
    print(f"   [Task ID]: {ocr_job.id}")

    print("\n🚀 Sending LLM Task to 'llm_queue'...")
    llm_job = test_app.send_task(
        "task.llm.generate_summary",
        args=["Artificial intelligence is transforming software engineering by automating tasks..."],
        queue="llm_queue"
    )
    print(f"   [Task ID]: {llm_job.id}")

    print("\n⏳ Waiting for OCR Worker to finish (happy path)...")
    ocr_result = ocr_job.get(timeout=15)
    print(f"✅ OCR Result: {ocr_result}")

    print("\n⏳ Waiting for LLM Worker to finish (happy path)...")
    llm_result = llm_job.get(timeout=15)
    print(f"✅ LLM Result: {llm_result}")

    print("\n🔥 Sending FAILING OCR Task to 'ocr_queue'...")
    ocr_fail_job = test_app.send_task(
        "task.ocr.process_document",
        args=["fail_me"],
        queue="ocr_queue"
    )
    print(f"   [Failing Task ID]: {ocr_fail_job.id}")

    print("\n🔥 Sending FAILING LLM Task to 'llm_queue'...")
    llm_fail_job = test_app.send_task(
        "task.llm.generate_summary",
        args=["fail_me"],
        queue="llm_queue"
    )
    print(f"   [Failing Task ID]: {llm_fail_job.id}")

    print("\n⏳ Waiting 5 seconds for workers to process and reject failing tasks...")
    time.sleep(5)

    print("\n🔎 Checking DLQs for routed messages...")
    check_dlq("ocr_dlq")
    check_dlq("llm_dlq")

def check_dlq(queue_name):
    print(f"Polling '{queue_name}'...")
    try:
        with Connection(broker_url) as conn:
            with conn.SimpleQueue(queue_name) as simple_queue:
                try:
                    message = simple_queue.get(block=True, timeout=3)
                    print(f"  🎉 Found dead-lettered message in '{queue_name}'!")
                    print(f"  - Headers: {message.headers}")
                    print(f"  - Payload: {message.payload}")
                    message.ack()  # Remove it from DLQ to leave it clean
                except simple_queue.Empty:
                    print(f"  ❌ No messages in '{queue_name}'.")
    except Exception as e:
        print(f"  Error accessing DLQ: {e}")

if __name__ == "__main__":
    run_tests()
