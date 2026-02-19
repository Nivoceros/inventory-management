"""
JWT dependency for FastAPI route protection.
Provides current user extraction from JWT tokens.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import User
from app.core.jwt import decode_token


# HTTP Bearer scheme for JWT
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get the current authenticated user from JWT token.
    
    Usage in routes:
        @app.get("/protected")
        async def protected_route(current_user: User = Depends(get_current_user)):
            return {"user_id": current_user.id}
    
    Args:
        credentials: HTTP Bearer credentials from request headers
        db: Database session
        
    Returns:
        User object if token is valid
        
    Raises:
        HTTPException 401: If token is invalid or expired
    """
    token = credentials.credentials
    
    # Decode the token
    token_data = decode_token(token)
    
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from database
    user = db.query(User).filter(User.id == token_data.user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure current user has ADMIN role.
    
    Usage in routes:
        @app.post("/admin/action")
        async def admin_action(current_user: User = Depends(get_admin_user)):
            return {"message": "Admin action performed"}
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User object if user is ADMIN
        
    Raises:
        HTTPException 403: If user is not ADMIN
    """
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user
