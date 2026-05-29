from app.db.session import Base
# pyrefly: ignore [missing-import]
from sqlalchemy import Column, Integer, String, Float

class Book(Base):
    __tablename__ = "books"

    id: int = Column(Integer, primary_key=True, index=True)
    title: str = Column(String(200), index=True)
    author: str = Column(String(100), nullable=False)
    isbn: str = Column(String(20), unique=True, nullable=False)
    price: float = Column(Float, nullable=False)