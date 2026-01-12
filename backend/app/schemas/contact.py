from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class ContactCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    subject: str = Field(..., min_length=1, max_length=255)
    message: str = Field(..., min_length=1, max_length=5000)


class ContactResponse(BaseModel):
    id: int
    name: str
    email: str
    subject: str
    message: str
    user_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
