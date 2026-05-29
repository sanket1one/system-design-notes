import json
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, HTTPException, Depends, status
# pyrefly: ignore [missing-import]
from sqlalchemy import select


from app.core.config import settings
from app.db.session import get_db
from app.db.redis import redis_manager
from app.models.book import Book
from app.schemas.book import BookCreate, BookResponse



router = APIRouter(prefix="/books", tags=["Books"])


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
        book_in: BookCreate,
        db: AsyncSession = Depends(get_db),
):
    new_book = Book(**book_in.model_dump())
    db.add(new_book)
    await db.commit()
    await db.refresh(new_book)
    return new_book

@router.get("/{book_id}", response_model=BookResponse)
async def get_book(
        book_id: int,
        db: AsyncSession = Depends(get_db),
        cache=Depends(redis_manager.get_redis)
):
    cache_key = f"book:{book_id}"

    #1. Check Redis cache
    cache_book = await cache.get(cache_key)
    if cache_book:
        return json.loads(cache_book)
    
    #2. check the postgreSQL database
    result = await db.execute(select(Book).where(Book.id == book_id))
    book = result.scalar_one_or_none()

    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    
    # 3. store in REdis for 1 hour (3600s)
    # We convert the SQLAlchemy object to a dict then to a JSON string
    book_data = BookResponse.model_validate(book).model_dump_json()
    await cache.set(cache_key, book_data, ex=3600)

    return book