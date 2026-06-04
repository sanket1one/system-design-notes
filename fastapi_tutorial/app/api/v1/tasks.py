import uuid
from fastapi import APIRouter, status, HTTPException, Depends
from pydantic import BaseModel
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession
# pyrefly: ignore [missing-import]
from sqlalchemy import select
from app.db.session import get_db
from app.models.task_log import TaskLog

# pyrefly: ignore [missing-import]
from tasks.ocr import process_document
# pyrefly: ignore [missing-import]
from tasks.llm import generate_summary

router = APIRouter(prefix="/tasks", tags=["tasks"])

class OCRRequest(BaseModel):
    file_id: str

class LLMRequest(BaseModel):
    text_content: str

class TaskResponse(BaseModel):
    task_id: str
    status: str

@router.post("/ocr", response_model=TaskResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_ocr_task(request: OCRRequest, db: AsyncSession = Depends(get_db)):
    """
    Triggers an asynchronous OCR task.
    Uses the database state engine to track the task.
    """
    task_id = str(uuid.uuid4())
    
    # 1. Create PENDING state in DB
    db_task = TaskLog(task_id=task_id, status="PENDING")
    db.add(db_task)
    await db.commit()
    
    # 2. Trigger task asynchronously with the pre-generated ID
    process_document.apply_async(args=[request.file_id], task_id=task_id)
    
    return TaskResponse(task_id=task_id, status="PENDING")

@router.post("/llm", response_model=TaskResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_llm_task(request: LLMRequest, db: AsyncSession = Depends(get_db)):
    """
    Triggers an asynchronous LLM summary task.
    """
    task_id = str(uuid.uuid4())
    
    db_task = TaskLog(task_id=task_id, status="PENDING")
    db.add(db_task)
    await db.commit()
    
    generate_summary.apply_async(args=[request.text_content], task_id=task_id)
    
    return TaskResponse(task_id=task_id, status="PENDING")

@router.get("/{task_id}")
async def get_task_status(task_id: str, db: AsyncSession = Depends(get_db)):
    """
    Retrieve the status and result of a Celery task by its ID from the PostgreSQL database.
    """
    stmt = select(TaskLog).where(TaskLog.task_id == task_id)
    result = await db.execute(stmt)
    db_task = result.scalar_one_or_none()
    
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
        
    response = {
        "task_id": db_task.task_id,
        "status": db_task.status,
    }
    
    if db_task.status == "SUCCESS" and db_task.result:
        response["result"] = db_task.result
    elif db_task.status == "FAILED" and db_task.error:
        response["error"] = db_task.error
        
    return response
