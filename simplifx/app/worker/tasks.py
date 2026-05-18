from app.core.celery_app import celery_app
from app.services.rag_service import rag_service
import asyncio

@celery_app.task(name="app.worker.tasks.process_document")
def process_document(text: str, metadata: dict):
    # This is a synchronous wrapper for celery. If add_document was async, 
    # we'd need to use an event loop here. For now, Langchain Chroma is sync.
    rag_service.add_document(text, metadata)
    return f"Processed document successfully."
