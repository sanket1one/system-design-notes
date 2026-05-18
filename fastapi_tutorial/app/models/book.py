from app.db.session import Base

class Book(Base):
    __tablename__ = "books"

    id: int = Column(Integer, primary_key=True, index=True)
    title: str = Column(String(200), index=True)