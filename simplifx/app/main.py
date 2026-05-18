from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import auth, rag

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(rag.router, prefix=f"{settings.API_V1_STR}/rag", tags=["rag"])

@app.get("/")
async def root():
    return {"message": "Welcome to SimpliFX API"}
