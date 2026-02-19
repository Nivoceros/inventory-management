"""
Authentication routes for user registration and login.
Provides JWT-based authentication endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import User
from app.core.security import hash_password, verify_password
from app.core.jwt import create_access_token
from app.modules.auth.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    UserLoginResponse,
    RegisterResponse,
    UserResponse
)


# Create authentication router
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user.
    
    Args:
        request: User registration data (username, email, password)
        db: Database session dependency
        
    Returns:
        RegisterResponse with user data
        
    Raises:
        HTTPException 400: If username or email already exists
    """
    # Check if username already exists
    existing_user = db.query(User).filter(User.username == request.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email already exists
    existing_email = db.query(User).filter(User.email == request.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash the password
    password_hash = hash_password(request.password)
    
    # Create new user
    new_user = User(
        username=request.username,
        email=request.email,
        password_hash=password_hash,
        role="USER"  # Default role for new registrations
    )
    
    # Save to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return RegisterResponse(
        id=new_user.id,
        username=new_user.username,
        email=new_user.email,
        role=new_user.role,
        message="User registered successfully"
    )


@router.post("/login", response_model=UserLoginResponse)
async def login(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """
    Login a user and return JWT access token.
    
    Args:
        request: User login credentials (username, password)
        db: Database session dependency
        
    Returns:
        UserLoginResponse with access token and user data
        
    Raises:
        HTTPException 401: If credentials are invalid
    """
    # Find user by username
    user = db.query(User).filter(User.username == request.username).first()
    
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create JWT token
    access_token = create_access_token(
        user_id=user.id,
        username=user.username,
        email=user.email,
        role=user.role
    )
    
    return UserLoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role
        )
    )


@router.post("/logout")
async def logout():
    """
    Logout endpoint (token revocation handled on frontend).
    Note: JWTs are stateless, so logout is typically handled on the client side
    by removing the token from localStorage.
    
    Returns:
        Message confirming logout
    """
    return {"message": "Logged out successfully. Token removed from client."}
