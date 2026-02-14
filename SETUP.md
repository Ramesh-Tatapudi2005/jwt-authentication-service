# JWT Service Setup Guide

## Prerequisites

- Docker and Docker Compose installed
- OpenSSL installed (for local key generation)
- curl and jq (for testing)
- Bash shell

## Option 1: Docker Compose (Recommended)

### Quick Start (30 seconds)

```bash
# 1. Generate keys
./generate-keys.sh

# 2. Create environment file
cp .env.example .env

# 3. Start services
docker-compose up --build

# In another terminal:
# 4. Test the service
./test-auth-flow.sh
```

The service will be available at `http://localhost:8000`

### Access the Service

API Base URL: `http://localhost:8000`

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "JWT Authentication Service"
}
```

## Option 2: Local Development

### Setup

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate keys
./generate-keys.sh

# 4. Create .env file
cp .env.example .env

# 5. Update .env for local PostgreSQL (if using local DB)
# DATABASE_URL=postgresql://authuser:authpassword@localhost:5432/authdb

# 6. Start application
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Environment Variables

Create a `.env` file with these variables:

```env
API_PORT=8000
DATABASE_URL=postgresql://authuser:authpassword@db:5432/authdb
DB_USER=authuser
DB_PASSWORD=authpassword
DB_NAME=authdb
JWT_PRIVATE_KEY_PATH=./keys/private.pem
JWT_PUBLIC_KEY_PATH=./keys/public.pem
JWT_ALGORITHM=RS256
JWT_ISSUER=jwt-auth-service
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
```

## Troubleshooting

### Port Already in Use
```bash
# Change API_PORT in .env
API_PORT=8001
docker-compose up --build
```

### Database Connection Issues
```bash
# Check database is running (Docker)
docker-compose logs db

# Or test local PostgreSQL
psql -U authuser -d authdb -c "SELECT 1"
```

### Keys Not Found
```bash
# Regenerate keys
rm -rf keys/
./generate-keys.sh
docker-compose up --build
```

### Tests Fail with Connection Refused
```bash
# Wait for containers to be healthy
docker-compose ps

# Or check logs
docker-compose logs app
```

## Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Verification

After starting the service, verify all endpoints work:

```bash
# Health check
curl http://localhost:8000/health

# API info
curl http://localhost:8000/

# Run full test flow
./test-auth-flow.sh
```

## Database

### Connect to PostgreSQL (Docker)

```bash
docker-compose exec db psql -U authuser -d authdb
```

### View Tables

```sql
\dt
SELECT * FROM users;
SELECT * FROM refresh_tokens;
```

## Common API Examples

### Register User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

### Get Profile
```bash
curl -X GET http://localhost:8000/api/profile \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Verify Token
```bash
curl "http://localhost:8000/api/verify-token?token=YOUR_ACCESS_TOKEN"
```

### Refresh Token
```bash
curl -X POST http://localhost:8000/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "YOUR_REFRESH_TOKEN"
  }'
```

### Logout
```bash
curl -X POST http://localhost:8000/auth/logout \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "YOUR_REFRESH_TOKEN"
  }'
```

## Performance Notes

- Single instance: ~100 req/s
- Rate limiting: In-memory (suitable for single instance)
- Database: Connection pool of 10 with max 20 overflow
- Tokens: Stateless, no session storage required

For production multi-instance deployments, consider:
- Redis for distributed rate limiting
- Reverse proxy (nginx) for load balancing
- Token rotation strategy
- Refresh token revocation caching

## Security Checklist

- ✅ Private keys in `.gitignore`
- ✅ Password hashing with bcrypt (10 rounds)
- ✅ JWT signing with RSA-2048
- ✅ Rate limiting on login (5 attempts/minute/IP)
- ✅ Token expiration enforced
- ✅ Refresh token revocation on logout
- ✅ Secure HTTP headers
- ✅ Input validation on all endpoints

## Support

For issues or questions, refer to:
- [README.md](README.md) - Full documentation
- [.env.example](.env.example) - Environment variables
- Docker Compose logs: `docker-compose logs`
- Application logs: `docker-compose logs app`
