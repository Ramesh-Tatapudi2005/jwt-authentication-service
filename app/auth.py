import os
import secrets
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.models import User, RefreshToken
from app.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=10)


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def load_private_key() -> str:
    """Load the private key from file"""
    with open(settings.jwt_private_key_path, "r") as f:
        return f.read()


def load_public_key() -> str:
    """Load the public key from file"""
    with open(settings.jwt_public_key_path, "r") as f:
        return f.read()


def create_access_token(username: str, user_id: int = None) -> str:
    """Create a JWT access token"""
    now = datetime.utcnow()
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    
    payload = {
        "iss": settings.jwt_issuer,
        "sub": username,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "roles": ["user"]
    }
    
    private_key = load_private_key()
    encoded_jwt = jwt.encode(
        payload,
        private_key,
        algorithm=settings.jwt_algorithm
    )
    
    return encoded_jwt


def create_refresh_token() -> str:
    """Generate a secure refresh token"""
    return secrets.token_urlsafe(32)


def save_refresh_token(db: Session, user_id: int, token: str) -> RefreshToken:
    """Save refresh token to database"""
    expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    
    db_token = RefreshToken(
        user_id=user_id,
        token=token,
        expires_at=expires_at
    )
    db.add(db_token)
    db.commit()
    db.refresh(db_token)
    
    return db_token


def verify_access_token(token: str) -> dict:
    """Verify and decode access token, return claims"""
    try:
        public_key = load_public_key()
        payload = jwt.decode(
            token,
            public_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except JWTError:
        return None


def verify_refresh_token(db: Session, token: str) -> RefreshToken:
    """Verify refresh token from database"""
    db_token = db.query(RefreshToken).filter(RefreshToken.token == token).first()
    
    if not db_token:
        return None
    
    if db_token.expires_at < datetime.utcnow():
        return None
    
    return db_token


def delete_refresh_token(db: Session, token: str):
    """Delete a refresh token from database"""
    db_token = db.query(RefreshToken).filter(RefreshToken.token == token).first()
    if db_token:
        db.delete(db_token)
        db.commit()


def get_user_by_username(db: Session, username: str) -> User:
    """Get user by username"""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> User:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> User:
    """Get user by id"""
    return db.query(User).filter(User.id == user_id).first()
