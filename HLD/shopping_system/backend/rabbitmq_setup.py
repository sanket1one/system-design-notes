import pika
import time
import logging
from config import settings

# ---------------------------------------------------------
# Production Best Practice: Structured Logging
# ---------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("rabbitmq_setup")

def setup_rabbitmq():
    # Production Best Practice: Exponential Backoff for Connection Retries
    connection = None
    retries = 0
    max_retries = 10
    
    while not connection and retries < max_retries:
        try:
            logger.info(f"Attempting to connect to RabbitMQ at {settings.RABBITMQ_HOST} (Attempt {retries + 1}/{max_retries})")
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=settings.RABBITMQ_HOST))
        except pika.exceptions.AMQPConnectionError:
            wait_time = min(2 ** retries, 30) # Exponential backoff capped at 30 seconds
            logger.warning(f"RabbitMQ not ready yet. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)
            retries += 1
            
    if not connection:
        logger.error("Failed to connect to RabbitMQ after maximum retries. Exiting.")
        exit(1)

    channel = connection.channel()

    try:
        # 1. Declare Exchanges (durable=True prevents loss on RabbitMQ restart)
        channel.exchange_declare(exchange='default', exchange_type='direct', durable=True)
        channel.exchange_declare(exchange='shop.topic', exchange_type='topic', durable=True)
        channel.exchange_declare(exchange='shop.fanout', exchange_type='fanout', durable=True)
        channel.exchange_declare(exchange='shop.dlx', exchange_type='direct', durable=True)

        # 2. Declare Queues
        channel.queue_declare(queue='dlq_queue', durable=True)
        
        args = {
            'x-dead-letter-exchange': 'shop.dlx',
            'x-dead-letter-routing-key': 'dlq'
        }
        channel.queue_declare(queue='order_queue', durable=True, arguments=args)

        channel.queue_declare(queue='notification_user_queue', durable=True)
        channel.queue_declare(queue='notification_admin_queue', durable=True)
        channel.queue_declare(queue='analytics_queue', durable=True)

        # 3. Bind Queues to Exchanges
        channel.queue_bind(exchange='shop.dlx', queue='dlq_queue', routing_key='dlq')
        channel.queue_bind(exchange='default', queue='order_queue', routing_key='order')
        channel.queue_bind(exchange='shop.fanout', queue='notification_user_queue')
        channel.queue_bind(exchange='shop.fanout', queue='notification_admin_queue')
        channel.queue_bind(exchange='shop.topic', queue='analytics_queue', routing_key='order.completed.*')

        logger.info("✅ RabbitMQ Queues, Exchanges, and Bindings configured successfully!")
    except Exception as e:
        logger.error(f"Error configuring RabbitMQ: {e}")
        raise
    finally:
        connection.close()

if __name__ == "__main__":
    setup_rabbitmq()
