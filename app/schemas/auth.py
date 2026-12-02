from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime

class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class SignupResponse(BaseModel):
    id: UUID
    email: EmailStr
    created_at: datetime

