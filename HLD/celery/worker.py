from celery import Celery

celery_app = Celery(
    'tasks',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/1'
)

@celery_app.task(name="generate_report_task")
def generate_report_task(user_id: str, data_filter: dict):
    import time
    time.sleep(10)
    return f"Report for {user_id} generated successfully"