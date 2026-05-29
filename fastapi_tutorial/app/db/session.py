# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
)

class Base(DeclarativeBase):
    pass

async_session = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

# Dependency function to get an async session
async def get_db():
    async with async_session() as session:
        yield session