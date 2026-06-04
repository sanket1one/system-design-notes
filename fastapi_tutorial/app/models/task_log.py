from app.db.session import Base
# pyrefly: ignore [missing-import]
from sqlalchemy import Column, String, Text, DateTime
from datetime import datetime

class TaskLog(Base):
    __tablename__ = "task_log"

    task_id: str = Column(String(36), primary_key=True, index=True)
    status: str = Column(String(50), nullable=False, default="PENDING")
    result: str = Column(Text, nullable=True)
    error: str = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
