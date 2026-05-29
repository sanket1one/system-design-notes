import time
from worker_app.core.celery_app import celery_app

@celery_app.task(name="task.llm.generate_summary")
def generate_summary(text_content: str) -> str:
    """ A CPU intensive task that simulates calling a Large Language Model."""
    print(f"[LLM Worker] Generating summary for {len(text_content)} characters...")
    if "fail" in text_content.lower():
        raise ValueError(f"Simulating processing failure for content: {text_content[:20]}")
    time.sleep(8)
    return f"Generated Summary of {len(text_content)} chars: {text_content[:50]}..."