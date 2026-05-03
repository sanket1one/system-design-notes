"""
Troubleshooting a task stuck in PENDING is a classic senior-level interview question because it tests your understanding of the entire ecosystem: FastAPI → RabbitMQ → Celery Worker → Result Backend.

When a task stays in PENDING, it usually means one of two things: it either never started or the system forgot it finished.

The "Diagnostic Checklist" for an Interview
If Gaurav or Barjinder ask you to debug this, walk through these four layers in order:

1. The Producer/Broker Connection (Did it even reach the queue?)
The Issue: FastAPI thinks it sent the task, but the broker never received it.

How to check: Use the RabbitMQ management dashboard or rabbitmqctl list_queues.

The Fix: Check the CELERY_BROKER_URL. If the broker is full or the connection is refused, the task never enters the queue.

2. Worker Availability (Is anyone listening?)
The Issue: The task is in the queue, but no worker is picking it up.

Common Causes: * The workers are offline.

The worker is listening to a different queue (e.g., worker is on default, but task was sent to heavy_tasks).

The "Hanging Worker": All worker slots are occupied by other tasks that are stuck or taking too long.

How to check: Run celery -A your_project inspect active. If it returns nothing, your workers aren't connected.

3. The Result Backend (The most common "Fake" Pending)
The Issue: The task actually finished, but Celery cannot write the "SUCCESS" status to the backend (Redis/MongoDB).

Crucial Insight: By default, if no Result Backend is configured, Celery returns PENDING for every task ID it doesn't recognize.

The Fix: Ensure CELERY_RESULT_BACKEND is correctly configured. If the worker can't reach the backend, it finishes the job but the API will wait forever for a status update.

4. Task Acknowledgment & Visibility Timeout
The Issue: The worker picked up the task but crashed before telling RabbitMQ. RabbitMQ waits for a "Visibility Timeout" before letting another worker try.

The Fix: Check the worker logs for MemoryError or Segmentation Fault.

The "Senior" Troubleshooting Response
When answering, structure your response like this to show you've lived these problems:

"If a task is stuck in PENDING, I first verify if the workers are actually consuming from the correct queue using celery inspect.

Most often, in a production environment like we had at Anervea, this happens because of a Result Backend mismatch. If the worker successfully processes the task but cannot write to the Redis backend due to a network blip or incorrect credentials, the state remains PENDING from the API's perspective.

I also check for 'Ghost Tasks': if a worker is killed abruptly (SIGKILL), RabbitMQ might hold that task in an unacknowledged state until the visibility timeout expires, making it appear stuck when it’s actually waiting to be re-delivered."

Common "Gotcha" Question:
"What if I call .get() on a task that doesn't exist?"

Answer: Celery will return PENDING. It doesn't know the difference between a task that is waiting to start and a task ID that never existed because it doesn't keep a permanent record of every possible ID until the backend is updated.
"""