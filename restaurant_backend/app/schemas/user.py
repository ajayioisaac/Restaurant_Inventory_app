from pydantic import BaseModel, EmailStr, Field
from typing import Optional 
from datetime import datetime

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    role: str = Field(..., min_length=3, max_length=20)
    password: str
    email: EmailStr
    
    

class UserCreate(UserBase):
    password_hash: str = Field(..., min_length=8, max_length=128)

class UserResponse(UserBase):
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    role: Optional[str] = Field(None, min_length=3, max_length=20)
    email: Optional[EmailStr] = None

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

    class Config:
        orm_mode = True
