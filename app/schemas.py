from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional
from datetime import datetime


class UserRegister(BaseModel):
    username: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8)

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        """Validate password has at least one number and one special character"""
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one number')
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(char in special_chars for char in v):
            raise ValueError('Password must contain at least one special character')
        return v


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    id: int
    username: str
    email: str
    roles: List[str] = ["user"]

    class Config:
        from_attributes = True


class AccessTokenResponse(BaseModel):
    token_type: str = "Bearer"
    access_token: str
    expires_in: int
    refresh_token: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class TokenVerifyResponse(BaseModel):
    valid: bool
    claims: Optional[dict] = None
    reason: Optional[str] = None


class LogoutRequest(BaseModel):
    refresh_token: str


class RegisterResponse(BaseModel):
    id: int
    username: str
    message: str


class ErrorResponse(BaseModel):
    error: str
    message: str
