# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_sizer=20,
    max_overflow=10,
    poll_pre_ping=True,
)

async_session = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

# Dependency function to get an async session
async def get_db():
    async with async_session() as session:
        yield session