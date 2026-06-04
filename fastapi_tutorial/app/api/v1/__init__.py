from fastapi import APIRouter

from . import documents
from . import books
from . import auth
from . import tasks

api_v1_router = APIRouter(prefix="/v1")
api_v1_router.include_router(documents.router)
api_v1_router.include_router(books.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(tasks.router)

__all__ = ["api_v1_router"]