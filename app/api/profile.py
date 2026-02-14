from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    RefreshTokenRequest, AccessTokenResponse,
    UserProfileResponse, TokenVerifyResponse, LogoutRequest
)
from app.auth import (
    verify_access_token, verify_refresh_token, delete_refresh_token,
    create_access_token, get_user_by_id, get_user_by_username
)
from typing import Optional

router = APIRouter(tags=["api"])


def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """Dependency to verify JWT and get current user"""
    
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No authorization token provided"
        )
    
    token = authorization
    # Remove "Bearer " prefix if present
    if token.startswith("Bearer "):
        token = token[7:]
    
    # Verify token
    payload = verify_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    username = payload.get("sub")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token claims"
        )
    
    return username


@router.post("/auth/refresh", response_model=AccessTokenResponse)
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access token using refresh token"""
    
    # Verify refresh token
    db_token = verify_refresh_token(db, request.refresh_token)
    
    if not db_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
    
    # Get user
    user = get_user_by_id(db, db_token.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Create new access token
    access_token = create_access_token(user.username, user.id)
    
    return AccessTokenResponse(
        token_type="Bearer",
        access_token=access_token,
        expires_in=15 * 60  # 900 seconds
    )


@router.get("/api/profile", response_model=UserProfileResponse)
def get_profile(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user profile (protected route)"""
    
    # Get user from database
    user = get_user_by_username(db, current_user)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return UserProfileResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        roles=["user"]
    )


@router.get("/api/verify-token", response_model=TokenVerifyResponse)
def verify_token(token: str = None, db: Session = Depends(get_db)):
    """Verify a JWT token and return its claims"""
    
    if not token:
        return TokenVerifyResponse(
            valid=False,
            reason="No token provided"
        )
    
    # Verify token
    payload = verify_access_token(token)
    
    if payload is None:
        # Try to determine reason
        try:
            from jose import jwt
            from app.auth import load_public_key
            public_key = load_public_key()
            jwt.decode(token, public_key, algorithms=["RS256"])
        except Exception as e:
            if "expired" in str(e).lower():
                return TokenVerifyResponse(
                    valid=False,
                    reason="Token has expired"
                )
            else:
                return TokenVerifyResponse(
                    valid=False,
                    reason="Invalid token signature"
                )
        
        return TokenVerifyResponse(
            valid=False,
            reason="Invalid token"
        )
    
    # Return valid token with claims
    return TokenVerifyResponse(
        valid=True,
        claims={
            "iss": payload.get("iss"),
            "sub": payload.get("sub"),
            "exp": payload.get("exp"),
            "roles": payload.get("roles", ["user"])
        }
    )


@router.post("/auth/logout", status_code=204)
def logout(request: LogoutRequest, db: Session = Depends(get_db)):
    """Logout user by revoking refresh token"""
    
    # Delete refresh token from database
    delete_refresh_token(db, request.refresh_token)
    
    return None
