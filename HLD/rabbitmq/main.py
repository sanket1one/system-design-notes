import os
import pika
import json
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")

@app.post("/send-message")
async def send_message(message: dict):
    # Establish connection
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
    channel = connection.channel()

    # Declare queue (Durable so messages aren't lost on restart)
    channel.queue_declare(queue='task_queue', durable=True)

    # Publish message
    channel.basic_publish(
        exchange='',
        routing_key='task_queue',
        body=json.dumps(message),
        properties=pika.BasicProperties(
            delivery_mode=2,  # make message persistent
        )
    )

    connection.close()
    return {"status": "Message sent to RabbitMQ", "message": message}

@app.get("/")
def read_root():
    return {"message": "FastAPI is running. POST to /send-message to test RabbitMQ."}
