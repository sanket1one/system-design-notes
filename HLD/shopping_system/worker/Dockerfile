FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# The default command will be overridden in docker-compose.yml depending on the worker type
CMD ["celery", "-A", "celery_app", "worker", "--loglevel=info"]
