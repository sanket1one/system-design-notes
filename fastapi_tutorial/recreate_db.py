import asyncio
# pyrefly: ignore [missing-import]
from app.db.session import engine, Base

# IMPORTANT: We must import all models here so that SQLAlchemy 
# registers them on the Base.metadata object before dropping/creating.
from app.models.book import Book
from app.models.document import Document
from app.models.user import User
from app.models.task_log import TaskLog

async def reset_database():
    print("🧹 Dropping all existing tables...")
    async with engine.begin() as conn:
        # Drop all tables safely
        await conn.run_sync(Base.metadata.drop_all)
        
    print("🏗️ Creating all tables with updated schemas...")
    async with engine.begin() as conn:
        # Recreate tables with new columns (category, created_at, etc.)
        await conn.run_sync(Base.metadata.create_all)
        
    print("✅ Database successfully reset and synchronized!")

if __name__ == "__main__":
    asyncio.run(reset_database())
