# RateGuard User Guide

## Introduction
RateGuard is an API Gateway that sits between your clients and your upstream services to monitor and rate-limit API usage.

## 1. Authentication
To use the API, you must first register an account and log in.
- **Register**: `POST /auth/register` with `{"email": "your_email", "password": "your_password"}`
- **Login**: `POST /auth/login` to receive a JWT access token.

## 2. API Key Management
For your applications to access the protected upstream endpoints through RateGuard, they need an API Key.
- **Create**: Send a `POST /api-keys/` request with the JWT in the `Authorization` header. You will receive a `raw_key` which you must save securely.
- **Revoke**: Send a `DELETE /api-keys/{id}` to revoke a key.

## 3. Rate Limiting
Rate limits are automatically applied by the middleware to all incoming requests.
- Anonymous requests are rejected if limits are reached.
- Authenticated requests (via API Key in `X-API-Key` header or JWT in `Authorization` header) are tracked and rate-limited.
- If a client exceeds the limit, they receive a `429 Too Many Requests` response.

## 4. Dashboard
Visit `http://localhost:8000/dashboard` in your browser to view the beautiful Analytics Dashboard.
You can monitor:
- Total traffic vs Allowed vs Blocked requests.
- Top hit endpoints.
- Overall system health.
