import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    api_port: int = int(os.getenv("API_PORT", "8000"))
    database_url: str = os.getenv("DATABASE_URL", "postgresql://authuser:authpassword@db:5432/authdb")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "RS256")
    jwt_issuer: str = os.getenv("JWT_ISSUER", "jwt-auth-service")
    jwt_private_key_path: str = os.getenv("JWT_PRIVATE_KEY_PATH", "./keys/private.pem")
    jwt_public_key_path: str = os.getenv("JWT_PUBLIC_KEY_PATH", "./keys/public.pem")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
