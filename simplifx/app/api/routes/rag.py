from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.api.dependencies import get_current_active_user, require_role
from app.db.models import User
from app.worker.tasks import process_document
from app.services.rag_service import rag_service

router = APIRouter()

class DocumentIn(BaseModel):
    text: str
    metadata: dict = {}

class QueryIn(BaseModel):
    question: str

@router.post("/ingest")
async def ingest_document(
    doc: DocumentIn, 
    current_user: User = Depends(require_role("admin")) # Only admin can ingest
):
    # Send to background worker
    process_document.delay(doc.text, doc.metadata)
    return {"message": "Document ingestion started in background."}

@router.post("/query")
async def query_rag(
    query_in: QueryIn,
    current_user: User = Depends(get_current_active_user) # Any active user can query
):
    answer = rag_service.query(query_in.question)
    return {"question": query_in.question, "answer": answer}
