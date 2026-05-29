FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["celery", "-A", "worker_app.core.celery_app.celery_app", "worker", "--loglevel=info", "-Q", "llm_queue"]
