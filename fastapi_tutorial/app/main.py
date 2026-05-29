from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.redis import redis_manager
from app.api.v1 import api_v1_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await redis_manager.connect()
    yield
    await redis_manager.disconnect()


app = FastAPI(lifespan=lifespan)

app.include_router(api_v1_router)

@app.get("/")
def read_root():
    return {"Hello": "World"}