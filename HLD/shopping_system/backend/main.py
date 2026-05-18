import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, BackgroundTasks, Depends, HTTPException, status
from pydantic import BaseModel
from celery import Celery
from motor.motor_asyncio import AsyncIOMotorClient

from config import settings

# ---------------------------------------------------------
# Production Best Practice: Structured Logging
# ---------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("shopping_api")

# ---------------------------------------------------------
# Production Best Practice: Lifespan Event for DB Connections
# ---------------------------------------------------------
class Database:
    client: AsyncIOMotorClient = None

db_state = Database()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up FastAPI application...")
    db_state.client = AsyncIOMotorClient(settings.MONGO_URL)
    logger.info("Connected to MongoDB.")
    yield
    # Shutdown
    logger.info("Shutting down FastAPI application...")
    db_state.client.close()
    logger.info("Closed MongoDB connection.")

app = FastAPI(title="Shopping System API", lifespan=lifespan)

# Celery Initialization
celery_app = Celery(
    'shopping_system', 
    broker=settings.CELERY_BROKER_URL, 
    backend=settings.CELERY_RESULT_BACKEND
)

# ---------------------------------------------------------
# Production Best Practice: Dependency Injection
# ---------------------------------------------------------
async def get_db():
    if not db_state.client:
        raise HTTPException(status_code=500, detail="Database not initialized")
    return db_state.client.shopping_db

class OrderRequest(BaseModel):
    item_name: str
    category: str = "general"
    quantity: int
    fail_on_purpose: bool = False

@app.post("/orders/", status_code=status.HTTP_201_CREATED)
async def create_order(order: OrderRequest, db=Depends(get_db)):
    order_id = str(uuid.uuid4())
    logger.info(f"Received order request: {order_id} for {order.item_name}")
    
    order_doc = {
        "order_id": order_id,
        "item_name": order.item_name,
        "category": order.category,
        "quantity": order.quantity,
        "status": "PENDING"
    }
    await db.orders.insert_one(order_doc)
    
    # Send task via the 'default' exchange defined by Pika
    # Best Practice: Avoid passing complex objects (like full dicts) to Celery. 
    # Passing IDs and primitive types is safer and prevents serialization issues.
    task = celery_app.send_task(
        'tasks.process_order',
        args=[order_id, order.category, order.fail_on_purpose],
        exchange='default',
        routing_key='order'
    )
    logger.info(f"Dispatched Celery task {task.id} for order {order_id}")
    
    return {
        "message": "Order placed successfully. Processing in background.", 
        "order_id": order_id, 
        "status": "PENDING"
    }

@app.get("/orders/{order_id}")
async def get_order(order_id: str, db=Depends(get_db)):
    order = await db.orders.find_one({"order_id": order_id}, {"_id": 0})
    if order:
        return order
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
