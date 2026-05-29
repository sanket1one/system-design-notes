from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserBase(BaseModel):
    email: EmailStr = Field(..., min_length=1, max_length=200, description="The email of the user")

class UserCreate(UserBase):
    password: str = Field(..., min_length=1, max_length=200, description="The password of the user")

class UserResponse(UserBase):
    id: int 
    is_active: bool
    role: str

    #ignore hashed password while returning
    model_config = {
        "from_attributes": True,
        "exclude": ["hashed_password"]
    }