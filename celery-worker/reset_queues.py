import os
# pyrefly: ignore [missing-import]
from kombu import Connection

def reset():
    # Try to get broker URL from env
    broker_url = os.getenv("CELERY_BROKER_URL")

    if not broker_url:
        # Try to load from worker-ocr/.env
        try:
            with open("worker-ocr/.env", "r") as f:
                for line in f:
                    if line.startswith("CELERY_BROKER_URL="):
                        broker_url = line.strip().split("=", 1)[1]
                        break
        except Exception:
            pass

    if not broker_url:
        broker_url = "amqp://guest:guest@localhost:5672//"

    # Replace host.docker.internal with localhost if running from the host
    if "host.docker.internal" in broker_url:
        broker_url = broker_url.replace("host.docker.internal", "localhost")

    print(f"Connecting to RabbitMQ broker at: {broker_url}")

    queues_to_delete = ["ocr_queue", "llm_queue"]

    try:
        with Connection(broker_url) as conn:
            channel = conn.channel()
            for q in queues_to_delete:
                try:
                    print(f"Deleting queue: {q}...")
                    channel.queue_delete(queue=q)
                    print(f"Queue '{q}' deleted successfully (or did not exist).")
                except Exception as e:
                    print(f"Could not delete queue '{q}': {e}")
        print("Reset completed successfully.")
    except Exception as e:
        print(f"Failed to connect or perform reset: {e}")

if __name__ == "__main__":
    reset()
