"""
JWT (JSON Web Token) utilities for token creation and validation.
Handles token generation and user extraction from tokens.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from pydantic import BaseModel
from app.core.config import get_settings


class TokenData(BaseModel):
    """Data structure for decoded JWT token."""
    user_id: int
    username: str
    email: str
    role: str


def create_access_token(
    user_id: int,
    username: str,
    email: str,
    role: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    
    Args:
        user_id: The user's ID
        username: The user's username
        email: The user's email
        role: The user's role (ADMIN or USER)
        expires_delta: Optional expiration time delta
        
    Returns:
        The encoded JWT token
    """
    settings = get_settings()
    
    # Calculate expiration time
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    # Data to encode in token
    to_encode = {
        "sub": user_id,
        "username": username,
        "email": email,
        "role": role,
        "exp": expire
    }
    
    # Encode and return token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[TokenData]:
    """
    Decode and validate a JWT token.
    
    Args:
        token: The JWT token to decode
        
    Returns:
        TokenData if valid, None if invalid or expired
    """
    try:
        settings = get_settings()
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        user_id: int = payload.get("sub")
        username: str = payload.get("username")
        email: str = payload.get("email")
        role: str = payload.get("role")
        
        if user_id is None or username is None:
            return None
        
        return TokenData(
            user_id=user_id,
            username=username,
            email=email,
            role=role
        )
    except JWTError:
        return None
