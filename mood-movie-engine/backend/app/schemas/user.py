"""
Pydantic schemas for user-related request/response validation.
These are the data shapes that FastAPI validates at the HTTP boundary.
They are separate from the SQLAlchemy ORM models in app/models/.
"""
from datetime import datetime

from pydantic import BaseModel, EmailStr, field_validator


class UserRegisterRequest(BaseModel):
    """Request body for POST /auth/register."""
    username: str
    email: EmailStr
    password: str

    @field_validator("username")
    @classmethod
    def username_length(cls, v: str) -> str:
        if len(v.strip()) < 3:
            raise ValueError("Username must be at least 3 characters.")
        if len(v) > 50:
            raise ValueError("Username must be 50 characters or fewer.")
        return v.strip()

    @field_validator("password")
    @classmethod
    def password_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v


class UserLoginRequest(BaseModel):
    """Request body for POST /auth/login."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Response body after a successful login."""
    access_token: str
    token_type: str = "bearer"


class UserPublicResponse(BaseModel):
    """Public-safe user data returned from protected endpoints."""
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}
