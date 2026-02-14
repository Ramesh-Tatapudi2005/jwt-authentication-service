#!/bin/bash

# JWT Authentication Service - Test Flow Script
# This script tests the complete authentication flow

set -e

# Configuration
API_URL="${API_URL:-http://localhost:8000}"
TEST_USERNAME="testuser_$(date +%s)"
TEST_EMAIL="test_$(date +%s)@example.com"
TEST_PASSWORD="TestPass123!"

echo "=== JWT Authentication Service - Test Flow ==="
echo "API URL: $API_URL"
echo ""

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper function to print step
step_number=1
print_step() {
    echo -e "${YELLOW}Step $step_number: $1${NC}"
    ((step_number++))
}

# Step 1: Register a new user
print_step "Register a new user"
REGISTER_RESPONSE=$(curl -s -X POST "$API_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d "{
    \"username\": \"$TEST_USERNAME\",
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"$TEST_PASSWORD\"
  }")

echo "Response: $REGISTER_RESPONSE"
USER_ID=$(echo "$REGISTER_RESPONSE" | jq -r '.id // empty')

if [ -z "$USER_ID" ]; then
    echo -e "${RED}Failed to register user${NC}"
    exit 1
fi

echo -e "${GREEN}User registered successfully (ID: $USER_ID)${NC}"
echo ""

# Step 2: Login with the new user
print_step "Login with the new user credentials"
LOGIN_RESPONSE=$(curl -s -X POST "$API_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"username\": \"$TEST_USERNAME\",
    \"password\": \"$TEST_PASSWORD\"
  }")

echo "Response: $LOGIN_RESPONSE"
ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token // empty')
REFRESH_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.refresh_token // empty')
EXPIRES_IN=$(echo "$LOGIN_RESPONSE" | jq -r '.expires_in // empty')

if [ -z "$ACCESS_TOKEN" ]; then
    echo -e "${RED}Failed to login${NC}"
    exit 1
fi

echo -e "${GREEN}Login successful${NC}"
echo "Access Token (first 50 chars): ${ACCESS_TOKEN:0:50}..."
echo "Refresh Token (first 50 chars): ${REFRESH_TOKEN:0:50}..."
echo "Expires In: $EXPIRES_IN seconds"
echo ""

# Step 3: Access protected route with access token
print_step "Access /api/profile with access token"
PROFILE_RESPONSE=$(curl -s -X GET "$API_URL/api/profile" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "Response: $PROFILE_RESPONSE"
PROFILE_USERNAME=$(echo "$PROFILE_RESPONSE" | jq -r '.username // empty')

if [ -z "$PROFILE_USERNAME" ] || [ "$PROFILE_USERNAME" != "$TEST_USERNAME" ]; then
    echo -e "${RED}Failed to access profile${NC}"
    exit 1
fi

echo -e "${GREEN}Profile accessed successfully${NC}"
echo "Username: $PROFILE_USERNAME"
echo ""

# Step 4: Refresh the access token
print_step "Refresh access token using refresh token"
REFRESH_RESPONSE=$(curl -s -X POST "$API_URL/auth/refresh" \
  -H "Content-Type: application/json" \
  -d "{
    \"refresh_token\": \"$REFRESH_TOKEN\"
  }")

echo "Response: $REFRESH_RESPONSE"
NEW_ACCESS_TOKEN=$(echo "$REFRESH_RESPONSE" | jq -r '.access_token // empty')

if [ -z "$NEW_ACCESS_TOKEN" ]; then
    echo -e "${RED}Failed to refresh token${NC}"
    exit 1
fi

echo -e "${GREEN}Token refreshed successfully${NC}"
echo "New Access Token (first 50 chars): ${NEW_ACCESS_TOKEN:0:50}..."
echo ""

# Step 5: Access profile with new access token
print_step "Access /api/profile with new access token"
PROFILE_RESPONSE2=$(curl -s -X GET "$API_URL/api/profile" \
  -H "Authorization: Bearer $NEW_ACCESS_TOKEN")

echo "Response: $PROFILE_RESPONSE2"
PROFILE_USERNAME2=$(echo "$PROFILE_RESPONSE2" | jq -r '.username // empty')

if [ -z "$PROFILE_USERNAME2" ] || [ "$PROFILE_USERNAME2" != "$TEST_USERNAME" ]; then
    echo -e "${RED}Failed to access profile with new token${NC}"
    exit 1
fi

echo -e "${GREEN}Profile accessed successfully with new token${NC}"
echo ""

# Step 6: Verify token
print_step "Verify the access token"
VERIFY_RESPONSE=$(curl -s -X GET "$API_URL/api/verify-token?token=$NEW_ACCESS_TOKEN")

echo "Response: $VERIFY_RESPONSE"
VALID=$(echo "$VERIFY_RESPONSE" | jq -r '.valid // empty')

if [ "$VALID" != "true" ]; then
    echo -e "${RED}Token verification failed${NC}"
    exit 1
fi

echo -e "${GREEN}Token verified successfully${NC}"
echo ""

# Step 7: Logout by revoking refresh token
print_step "Logout by revoking refresh token"
LOGOUT_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$API_URL/auth/logout" \
  -H "Content-Type: application/json" \
  -d "{
    \"refresh_token\": \"$REFRESH_TOKEN\"
  }")

HTTP_CODE=$(echo "$LOGOUT_RESPONSE" | tail -n1)
echo "HTTP Status Code: $HTTP_CODE"

if [ "$HTTP_CODE" != "204" ]; then
    echo -e "${RED}Logout failed (expected 204, got $HTTP_CODE)${NC}"
    exit 1
fi

echo -e "${GREEN}Logout successful (204 No Content)${NC}"
echo ""

# Step 8: Try to use refresh token after logout (should fail)
print_step "Attempt to use revoked refresh token (should fail)"
REVOKED_RESPONSE=$(curl -s -X POST "$API_URL/auth/refresh" \
  -H "Content-Type: application/json" \
  -d "{
    \"refresh_token\": \"$REFRESH_TOKEN\"
  }")

echo "Response: $REVOKED_RESPONSE"
ERROR=$(echo "$REVOKED_RESPONSE" | jq -r '.detail // empty')

if [ -z "$ERROR" ]; then
    echo -e "${RED}Expected error when using revoked token${NC}"
    exit 1
fi

echo -e "${GREEN}Correctly rejected revoked token${NC}"
echo ""

echo "=== ${GREEN}All tests passed successfully!${NC} ==="
