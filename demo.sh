#!/bin/bash

# Create a random email to avoid "user already exists" errors
EMAIL="demo_$RANDOM@example.com"

echo "=== RateGuard Demonstration Script ==="
echo "1. Registering new user: $EMAIL"
curl -s -X POST "http://127.0.0.1:8000/auth/register" \
     -H "Content-Type: application/json" \
     -d "{\"email\": \"$EMAIL\", \"password\": \"password123\"}" > /dev/null
echo "   [✓] User registered"

echo -e "\n2. Logging in to get access token..."
LOGIN_RES=$(curl -s -X POST "http://127.0.0.1:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d "{\"email\": \"$EMAIL\", \"password\": \"password123\"}")
TOKEN=$(echo $LOGIN_RES | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
echo "   [✓] JWT Token acquired"

echo -e "\n3. Generating API Key for Rate Limiting..."
API_RES=$(curl -s -X POST "http://127.0.0.1:8000/api-keys/" \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"name": "My Demo App"}')
API_KEY=$(echo $API_RES | grep -o '"raw_key":"[^"]*' | cut -d'"' -f4)
echo "   [✓] Your API Key is: $API_KEY"

echo -e "\n4. Simulating high traffic (15 rapid requests)..."
echo "   (Default burst capacity is 10, so expect the last 5 to be blocked)"
for i in {1..15}; do 
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X GET "http://127.0.0.1:8000/" -H "X-API-Key: $API_KEY")
  if [ "$STATUS" = "200" ]; then
    echo "   -> Request $i: HTTP $STATUS (Allowed)"
  else
    echo "   -> Request $i: HTTP $STATUS (Blocked - Rate Limit Exceeded)"
  fi
done

echo -e "\n=== Demo Complete! ==="
echo "You can now view the results on your dashboard at: http://127.0.0.1:8000/dashboard"
