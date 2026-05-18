import time
from celery.utils.log import get_task_logger
from pymongo import MongoClient

from celery_app import app
from config import settings

# ---------------------------------------------------------
# Production Best Practice: Celery Logging & DB Pooling
# ---------------------------------------------------------
logger = get_task_logger(__name__)

# The MongoClient maintains an internal connection pool.
# Initializing it at the module level allows workers to reuse the pool across tasks.
mongo_client = MongoClient(settings.MONGO_URL)
db = mongo_client.shopping_db

@app.task(bind=True, max_retries=2, name="tasks.process_order")
def process_order(self, order_id: str, category: str, fail_on_purpose: bool = False):
    """
    Simulates processing an order.
    Retry-Worker Design: Retries 2 times over 5 seconds. If it fails 3 times, 
    RabbitMQ automatically routes it to the Dead Letter Queue (DLQ).
    """
    attempt = self.request.retries + 1
    logger.info(f"📦 Processing order {order_id} (Attempt {attempt})")
    
    try:
        if fail_on_purpose:
            raise ValueError(f"Simulated network failure or inventory issue for order {order_id}!")
            
        # 1. Update Database
        result = db.orders.update_one(
            {"order_id": order_id}, 
            {"$set": {"status": "COMPLETED"}}
        )
        
        if result.matched_count == 0:
            logger.warning(f"⚠️ Order {order_id} not found in database during processing.")
            return f"Order {order_id} not found"

        logger.info(f"✅ Order {order_id} processed successfully.")
        
        # 2. Fanout Exchange: Notify User and Admin
        app.send_task(
            'tasks.handle_notification', 
            args=[order_id], 
            exchange='shop.fanout'
        )
        
        # 3. Topic Exchange: Analytics
        app.send_task(
            'tasks.update_analytics', 
            args=[order_id, category], 
            exchange='shop.topic', 
            routing_key=f'order.completed.{category}'
        )
        
        return f"Order {order_id} processed"  
    except Exception as exc:
        logger.error(f"❌ Failed to process order {order_id}. Error: {exc}")
        try:
            # Retry countdown=5 seconds
            raise self.retry(exc=exc, countdown=5)
        except self.MaxRetriesExceededError:
            logger.critical(f"💀 Max retries reached for order {order_id}. Routing to DLQ.")
            db.orders.update_one(
                {"order_id": order_id}, 
                {"$set": {"status": "FAILED_DLQ"}}
            )
            raise exc

@app.task(name="tasks.handle_notification")
def handle_notification(order_id: str):
    """
    Consumed by both notification_user_queue and notification_admin_queue.
    """
    logger.info(f"📩 Sending notification for order {order_id}")
    time.sleep(1) # Simulate sending email/sms
    return f"Notification sent for {order_id}"

@app.task(name="tasks.update_analytics")
def update_analytics(order_id: str, category: str):
    """
    Consumed by analytics_queue.
    """
    logger.info(f"📊 Updating analytics for order {order_id} in category '{category}'")
    time.sleep(1)
    return f"Analytics updated for {order_id}"

@app.task(name="tasks.generate_daily_report")
def generate_daily_report():
    """
    Cron job triggered by Celery Beat.
    """
    logger.info("📈 Generating daily sales report...")
    time.sleep(2)
    logger.info("📈 Report generated successfully.")
    return "Report Done"
