from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
import sys
import logging
from app.database import init_db
from app.api import auth as auth_routes
from app.api import profile as profile_routes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="JWT Authentication Service",
    description="Secure JWT-based authentication API with RSA asymmetric encryption",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    """Initialize database tables on startup"""
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        sys.exit(1)


# Include routers
app.include_router(auth_routes.router)
app.include_router(profile_routes.router)

# Health check endpoint
@app.get("/health")
def health_check():
    """Health check endpoint for container orchestration"""
    return {
        "status": "healthy",
        "service": "JWT Authentication Service"
    }


# Root endpoint
@app.get("/")
def root():
    """API root endpoint"""
    return {
        "name": "JWT Authentication Service",
        "version": "1.0.0",
        "endpoints": {
            "auth": {
                "register": "POST /auth/register",
                "login": "POST /auth/login",
                "refresh": "POST /auth/refresh",
                "logout": "POST /auth/logout"
            },
            "api": {
                "profile": "GET /api/profile",
                "verify_token": "GET /api/verify-token"
            }
        }
    }


# Custom exception handlers
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request, exc):
    """Handle SQLAlchemy exceptions"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "database_error",
            "message": "An error occurred while processing your request"
        }
    )


# 404 handler
@app.exception_handler(404)
async def not_found_exception_handler(request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "not_found",
            "message": "The requested resource was not found"
        }
    )


if __name__ == "__main__":
    import uvicorn
    from app.config import settings
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.api_port,
        reload=False
    )
