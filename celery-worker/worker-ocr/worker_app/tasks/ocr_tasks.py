import time

from worker_app.core.celery_app import celery_app

@celery_app.task(name="task.ocr.process_document")
def process_document(file_id: str) -> str:
    print(f"[OCR Worker] Starting CPU-intensive OCR for file: {file_id}")
    if "fail" in file_id.lower():
        raise ValueError(f"Invalid file_id '{file_id}': Simulating processing failure.")
    time.sleep(5)  # Simulating Tesseract/PaddleOCR execution
    return f"Extracted raw text content for file {file_id}"