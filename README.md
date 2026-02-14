# JWT Authentication Service

A secure, stateless authentication API built with Python using JSON Web Tokens (JWTs) with RSA-2048 asymmetric encryption. This service implements industry-standard security practices for token management, password hashing, and rate limiting.

## Features

- **RSA-2048 JWT Authentication**: Asymmetric encryption for secure token signing and verification
- **Access & Refresh Token System**: 15-minute access tokens with 7-day refresh tokens
- **Password Security**: bcrypt hashing with 10 rounds
- **Rate Limiting**: 5 requests per minute per IP on login endpoint
- **Stateless Architecture**: No session storage required
- **Docker Containerization**: Complete Docker and Docker Compose setup
- **Database Persistence**: PostgreSQL with SQLAlchemy ORM
- **Production Ready**: Health checks, error handling, and logging

## Prerequisites

- Docker and Docker Compose
- OpenSSL (for key generation)
- curl and jq (for testing)
- Python 3.11+ (for local development)

## Project Structure

```
jwt-service/
├── Dockerfile                 # Application container configuration
├── docker-compose.yml         # Docker Compose orchestration
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore file
├── generate-keys.sh          # RSA key pair generation script
├── test-auth-flow.sh         # Integration test script
├── README.md                 # This file
└── app/
    ├── main.py              # FastAPI application entry point
    ├── config.py            # Configuration management
    ├── database.py          # Database setup and session management
    ├── models.py            # SQLAlchemy ORM models
    ├── schemas.py           # Pydantic request/response schemas
    ├── auth.py              # Authentication utilities
    ├── api/
    │   ├── auth.py          # Authentication endpoints (register, login)
    │   └── profile.py       # Protected endpoints (profile, verify-token, logout)
    └── middleware/
        └── rate_limiter.py  # Rate limiting implementation
```

## Quick Start

### 1. Generate RSA Keys

```bash
./generate-keys.sh
```

This creates:
- `keys/private.pem` - Used to sign JWT tokens
- `keys/public.pem` - Used to verify JWT tokens

**Note**: Never commit these keys to version control. They are in `.gitignore`.

### 2. Create Environment File

```bash
cp .env.example .env
```

Customize environment variables as needed:

```env
API_PORT=8000
DATABASE_URL=postgresql://authuser:authpassword@db:5432/authdb
DB_USER=authuser
DB_PASSWORD=authpassword
DB_NAME=authdb
JWT_PRIVATE_KEY_PATH=./keys/private.pem
JWT_PUBLIC_KEY_PATH=./keys/public.pem
```

### 3. Start Services with Docker Compose

```bash
docker-compose up --build
```

This will:
- Build the application container
- Start PostgreSQL database
- Initialize database tables
- Start the FastAPI application on port 8000

Wait for all services to report healthy status (typically 30-60 seconds).

### 4. Run Integration Tests

In another terminal:

```bash
./test-auth-flow.sh
```

This tests the complete authentication flow:
1. Register a new user
2. Login and get tokens
3. Access protected endpoint
4. Refresh access token
5. Verify token validity
6. Logout and revoke refresh token

## API Endpoints

### Authentication Endpoints

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

**Password Requirements:**
- Minimum 8 characters
- At least one number
- At least one special character

**Response (201 Created):**
```json
{
  "id": 1,
  "username": "john_doe",
  "message": "User registered successfully"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "token_type": "Bearer",
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 900,
  "refresh_token": "secure_refresh_token_here"
}
```

**Rate Limiting:**
- Maximum 5 failed login attempts per minute per IP
- Returns 429 Too Many Requests after limit exceeded
- Includes `Retry-After` header with wait time

#### Refresh Token
```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "secure_refresh_token_here"
}
```

**Response (200 OK):**
```json
{
  "token_type": "Bearer",
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 900
}
```

#### Logout
```http
POST /auth/logout
Content-Type: application/json

{
  "refresh_token": "secure_refresh_token_here"
}
```

**Response:** 204 No Content

### Protected Endpoints

#### Get User Profile
```http
GET /api/profile
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "roles": ["user"]
}
```

### Public Endpoints

#### Verify Token
```http
GET /api/verify-token?token=<access_token>
```

**Response (200 OK - Valid Token):**
```json
{
  "valid": true,
  "claims": {
    "iss": "jwt-auth-service",
    "sub": "john_doe",
    "exp": 1234567890,
    "roles": ["user"]
  }
}
```

**Response (200 OK - Invalid Token):**
```json
{
  "valid": false,
  "reason": "Token has expired"
}
```

#### Health Check
```http
GET /health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "JWT Authentication Service"
}
```

## JWT Token Structure

### Header
```json
{
  "alg": "RS256",
  "typ": "JWT"
}
```

### Payload
```json
{
  "iss": "jwt-auth-service",
  "sub": "username",
  "iat": 1609459200,
  "exp": 1609460100,
  "roles": ["user"]
}
```

- **iss** (Issuer): Application identifier
- **sub** (Subject): Username
- **iat** (Issued At): Token creation timestamp
- **exp** (Expiration): Token expiration timestamp (15 minutes after iat)
- **roles**: User roles array

## Database Schema

### Users Table
```sql
users (
  id SERIAL PRIMARY KEY,
  username VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
)
```

### Refresh Tokens Table
```sql
refresh_tokens (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL FOREIGN KEY,
  token VARCHAR(512) UNIQUE NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
)
```

## Security Features

### Password Hashing
- Algorithm: bcrypt
- Salt rounds: 10
- Passwords are never stored in plaintext

### JWT Signing
- Algorithm: RS256 (RSA-PKCS1-v1.5)
- Key size: 2048 bits
- Private key never transmitted or shared

### Token Lifecycle
- **Access Token**: 15 minutes validity
- **Refresh Token**: 7 days validity
- Tokens are stateless (server doesn't store them)
- Refresh tokens are stored in database for revocation

### Rate Limiting
- Protects login endpoint against brute-force attacks
- 5 failed attempts per minute per IP address
- Separate counter per IP address
- Successful logins reset the counter

## Development

### Local Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Generate keys
./generate-keys.sh

# Set environment variables
cp .env.example .env

# Run application
python -m uvicorn app.main:app --reload
```

### Database Connection

For local development without Docker:

```bash
# Update .env DATABASE_URL to local PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/authdb

# Run migrations/create tables
python -c "from app.database import init_db; init_db()"
```

## Troubleshooting

### Keys Not Found
If you see `FileNotFoundError` for key files:
```bash
./generate-keys.sh
chmod +x generate-keys.sh
```

### Database Connection Error
Ensure PostgreSQL is running and connection string is correct:
```bash
# Test connection
psql -U authuser -d authdb -c "SELECT 1"
```

### Port Already in Use
Change `API_PORT` in `.env`:
```env
API_PORT=8001  # Use different port
```

### Rate Limit Testing
To test rate limiting with valid credentials:
```bash
for i in {1..6}; do
  curl -X POST http://localhost:8000/auth/login \
    -H "Content-Type: application/json" \
    -d '{"username":"test","password":"wrong"}'
  echo "Request $i"
done
```

## Performance Considerations

- **Connection Pooling**: SQLAlchemy pool configured with 10 connections
- **Stateless Design**: Scales horizontally without session synchronization
- **JWT Verification**: Public key loaded once on startup
- **Rate Limiting**: In-memory storage (sufficient for single instance)

For production multi-instance setup:
- Use Redis for distributed rate limiting
- Implement refresh token rotation
- Consider token blacklisting for immediate revocation

## License

MIT

## Support

For issues or questions, please refer to the project documentation or contact the development team.
