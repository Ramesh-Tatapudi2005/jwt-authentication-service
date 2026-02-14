#!/bin/bash

# JWT Authentication Service - Key Generation Script
# This script generates an RSA-2048 key pair for JWT signing and verification

# Create keys directory if it doesn't exist
mkdir -p keys

# Generate RSA-2048 private key
echo "Generating RSA-2048 private key..."
openssl genrsa -out keys/private.pem 2048

# Extract public key from private key
echo "Extracting public key..."
openssl rsa -in keys/private.pem -pubout -out keys/public.pem

# Set appropriate permissions
chmod 600 keys/private.pem
chmod 644 keys/public.pem

echo "Key generation completed successfully!"
echo "Private key: keys/private.pem"
echo "Public key: keys/public.pem"
