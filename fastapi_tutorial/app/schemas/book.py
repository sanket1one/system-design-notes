from pydantic import BaseModel

class BookBase(BaseModel):
    title: str
    author: str
    isbn: str
    price: float

class BookCreate(BookBase):
    pass

class BookResponse(BookBase):
    id: int
    model_config = {
        "from_attributes": True
    }