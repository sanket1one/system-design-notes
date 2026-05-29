from app.db.session import Base
# pyrefly: ignore [missing-import]
from sqlalchemy import Column, Integer, String, Boolean

class User(Base):
    __tablename__ = 'users'

    id: int = Column(Integer, primary_key=True, index=True)
    email: str = Column(String(200), unique=True, nullable=False, index=True)
    hashed_password: str = Column(String(200), nullable=False)
    is_active: bool = Column(Boolean, default=True, nullable=False)
    role: str = Column(String(200), default="user", nullable=False)