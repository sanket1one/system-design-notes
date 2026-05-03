from fastapi import FastAPI
from worker import celery_app, generate_report_task
from celery.result import AsyncResult

app = FastAPI()

@app.post("/generate-report/{user_id}")
async def generate_report(user_id: str, payload: dict):
    task = generate_report_task.delay(user_id, payload)
    return {
        "message": "Task Queued",
        "task_id": task.id
    }

@app.get("/task-status/{task_id}")
async def get_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "status": result.state,
        "result": result.result if result.ready() else None
    }
