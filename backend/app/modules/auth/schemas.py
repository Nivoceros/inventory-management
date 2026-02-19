"""
Pydantic schemas for user authentication requests and responses.
Used for data validation and serialization.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserRegisterRequest(BaseModel):
    """Request schema for user registration."""
    username: str = Field(..., min_length=3, max_length=100, description="Username (3-100 chars)")
    email: EmailStr = Field(..., description="Valid email address")
    password: str = Field(..., min_length=8, description="Password (minimum 8 chars)")
    
    class Config:
        examples = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "password": "SecurePass123"
            }
        }


class UserLoginRequest(BaseModel):
    """Request schema for user login."""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")
    
    class Config:
        examples = {
            "example": {
                "username": "john_doe",
                "password": "SecurePass123"
            }
        }


class UserResponse(BaseModel):
    """Response schema for user data (without password)."""
    id: int
    username: str
    email: str
    role: str
    
    class Config:
        from_attributes = True  # Allow SQLAlchemy model conversion


class UserLoginResponse(BaseModel):
    """Response schema for successful login."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    
    class Config:
        examples = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user": {
                    "id": 1,
                    "username": "john_doe",
                    "email": "john@example.com",
                    "role": "USER"
                }
            }
        }


class RegisterResponse(BaseModel):
    """Response schema for successful registration."""
    id: int
    username: str
    email: str
    role: str
    message: str = "User registered successfully"
    
    class Config:
        from_attributes = True
