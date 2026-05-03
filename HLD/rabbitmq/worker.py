import pika
import time
import os
import json
from dotenv import load_dotenv

load_dotenv()

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")

def callback(ch, method, properties, body):
    message = json.loads(body)
    print(f" [x] Worker Received: {message}")
    
    # Simulate processing time
    time.sleep(2)
    
    print(" [x] Processing Done")
    # Acknowledge the message
    ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    # Retry connection logic (RabbitMQ takes a few seconds to start)
    connection = None
    while not connection:
        try:
            print(f"Connecting to RabbitMQ at {RABBITMQ_HOST}...")
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ not ready yet, retrying in 5 seconds...")
            time.sleep(5)

    channel = connection.channel()

    # Ensure queue exists
    channel.queue_declare(queue='task_queue', durable=True)

    # Don't dispatch a new message to a worker until it has processed and acknowledged the previous one
    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(queue='task_queue', on_message_callback=callback)

    print(' [*] Waiting for messages. To exit press CTRL+C')
    channel.start_consuming()

if __name__ == '__main__':
    main()
