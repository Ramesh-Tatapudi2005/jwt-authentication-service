#!/bin/bash

# Check if keys exist
if [ ! -f /app/keys/private.pem ] || [ ! -f /app/keys/public.pem ]; then
    echo "Keys not found. Generating RSA-2048 key pair..."
    mkdir -p /app/keys
    openssl genrsa -out /app/keys/private.pem 2048 2>/dev/null
    openssl rsa -in /app/keys/private.pem -pubout -out /app/keys/public.pem 2>/dev/null
    chmod 600 /app/keys/private.pem
    chmod 644 /app/keys/public.pem
    echo "Keys generated successfully"
fi

# Start the application
exec python -m uvicorn app.main:app --host 0.0.0.0 --port ${API_PORT:-8000}
