from app.db.session import Base
# pyrefly: ignore [missing-import]
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

class Document(Base):
    __tablename__ = "documents"

    id: int = Column(Integer, primary_key=True, index=True)
    title: str = Column(String(200), index=True)
    content: str = Column(String(200), index=True)
    category: str = Column(String(200), index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


