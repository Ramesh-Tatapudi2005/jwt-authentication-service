from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    UserRegister, UserLogin, AccessTokenResponse,
    RegisterResponse, UserResponse, ErrorResponse
)
from app.models import User
from app.auth import (
    hash_password, verify_password, get_user_by_username,
    get_user_by_email, create_access_token, create_refresh_token,
    save_refresh_token
)
from app.middleware.rate_limiter import login_rate_limiter

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=RegisterResponse, status_code=201)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Register a new user"""
    
    # Check if username exists
    existing_user = get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )
    
    # Check if email exists
    existing_email = get_user_by_email(db, user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )
    
    # Create new user with hashed password
    hashed_password = hash_password(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return RegisterResponse(
        id=new_user.id,
        username=new_user.username,
        message="User registered successfully"
    )


@router.post("/login", response_model=AccessTokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db), request: Request = None):
    """Login user and return access and refresh tokens"""
    
    # Get client IP for rate limiting
    client_ip = request.client.host if request else "unknown"
    
    # Check rate limit (only count failed attempts)
    is_limited, rate_info = login_rate_limiter.is_rate_limited(client_ip)
    
    # Get user
    user = get_user_by_username(db, credentials.username)
    
    # Verify credentials
    if not user or not verify_password(credentials.password, user.password_hash):
        # Check rate limit again after failed attempt
        is_limited, rate_info = login_rate_limiter.is_rate_limited(client_ip)
        
        if is_limited:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed login attempts. Please try again later.",
                headers={
                    "Retry-After": str(rate_info["retry_after"]),
                    "X-RateLimit-Limit": str(rate_info["limit"]),
                    "X-RateLimit-Remaining": str(rate_info["remaining"])
                }
            )
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Reset rate limit on successful login
    login_rate_limiter.requests[client_ip] = []
    
    # Create tokens
    access_token = create_access_token(user.username, user.id)
    refresh_token = create_refresh_token()
    
    # Save refresh token to database
    save_refresh_token(db, user.id, refresh_token)
    
    return AccessTokenResponse(
        token_type="Bearer",
        access_token=access_token,
        expires_in=15 * 60,  # 900 seconds
        refresh_token=refresh_token
    )
