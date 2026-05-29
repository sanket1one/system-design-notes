from datetime import datetime
from pydantic import BaseModel, Field, model_validator
from typing import Optional


# 1. Base Schema: Contains fields common to both reading and writing.
class DocumentBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="The title of the document")
    content: str = Field(..., min_length=1, description="The content of the document")
    category: str = Field(..., min_length=1, max_length=50, description="The category of the document")

# 2. Creation schema (inherits from base)
class DocumentCreate(DocumentBase):
    pass

# 3. Update schema -> On Patch, every field must be Optional,
# otherwise client is forced to send the entire object
class DocumentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    category: Optional[str] = Field(None, min_length=1, max_length=50)

    @model_validator(mode="after")
    def check_at_least_one_field(self):
        if not (self.title or self.content or self.category):
            raise ValueError("At least one field must be present")
        return self


# 4. Response schema: used when returing data to the client (GET, POST, PUT, PATCH)
class DocumentResponse(DocumentBase):
    id: int
    created_at: datetime

    # Pydantic v2 configuration to allow parsing from ORM models (like SQLAlchemy)
    model_config = {
        "from_attributes": True
    }