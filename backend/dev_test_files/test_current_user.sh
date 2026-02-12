#!/bin/bash
# Test the /users/me endpoint after login
# Usage: After logging in through browser, paste your access_token here

if [ -z "$1" ]; then
    echo "Usage: bash test_current_user.sh <your_access_token>"
    exit 1
fi

TOKEN=$1

echo "Testing /api/v1/users/me with your token..."
echo ""

curl -s -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Cookie: access_token=$TOKEN" \
  | python -m json.tool

echo ""
echo "Expected: role should be 'consumer_admin'"
