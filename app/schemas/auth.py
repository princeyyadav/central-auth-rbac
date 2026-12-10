from pydantic import BaseModel, EmailStr, Field, StringConstraints
from uuid import UUID
from datetime import datetime
from app.constants.messages import AuthMessages
from typing import Annotated

class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class SignupResponse(BaseModel):
    id: UUID
    email: EmailStr
    created_at: datetime

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str

class RefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class LogoutRequest(BaseModel):
    refresh_token: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

class LogoutResponse(BaseModel):
    message: str = AuthMessages.LOGOUT_SUCCESSFUL