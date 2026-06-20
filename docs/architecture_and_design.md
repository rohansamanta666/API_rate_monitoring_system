# RateGuard - Architecture and Design Document

## Scope
RateGuard is a distributed API monitoring and rate limiting system designed as an API gateway. It intercepts incoming requests, authenticates them via JWT or API Keys, checks rate limits against configured policies, logs the request data, and provides an analytics dashboard to monitor usage, violations, and API health.

## Features
- **Authentication**: JWT-based user login and registration.
- **API Key Management**: Secure generation, revocation, and tracking of API keys.
- **Rate Limiting**: Token bucket algorithm using Redis to enforce RPM (Requests Per Minute), RPH (Requests Per Hour), and handle burst capacity.
- **Monitoring & Logging**: Middleware to intercept all requests, track latency, response codes, and store request logs.
- **Analytics Dashboard**: Web UI to view total requests, allowed/blocked metrics, traffic patterns, and rate limiting violations.

## Architecture
The application is built using a modern Python stack with a clean, decoupled architecture:
1. **Client**: Makes requests to the gateway.
2. **FastAPI Gateway**: The core web framework handling routing and middleware.
3. **Middleware Interceptor**: Intercepts requests, validates JWT/API Key, and contacts the Rate Limiter.
4. **Rate Limiter (Redis)**: Uses Redis to quickly check and update token buckets for high-performance rate limiting.
5. **Database (PostgreSQL)**: Stores persistent data like User accounts, API Keys, Rate Limit Policies, and Request Logs.
6. **Analytics Engine**: Aggregates data from PostgreSQL and Redis to serve the dashboard.

## Database Plan (ER Diagram)
The PostgreSQL database will contain the following normalized tables:

```mermaid
erDiagram
    Users ||--o{ APIKeys : owns
    Users ||--o{ RateLimitPolicies : manages
    APIKeys ||--o{ RequestLogs : generates
    Users ||--o{ RequestLogs : generates

    Users {
        int id PK
        string email
        string password_hash
        boolean is_active
        datetime created_at
    }
    APIKeys {
        int id PK
        int user_id FK
        string key_hash
        string name
        boolean is_active
        datetime created_at
    }
    RateLimitPolicies {
        int id PK
        int user_id FK
        string endpoint
        int rpm
        int rph
        int burst_capacity
        datetime created_at
    }
    RequestLogs {
        int id PK
        int user_id FK
        int api_key_id FK "nullable"
        string endpoint
        int response_code
        float latency_ms
        boolean was_blocked
        datetime timestamp
    }
    AnalyticsSnapshots {
        int id PK
        datetime snapshot_time
        int total_requests
        int total_blocked
        float avg_latency
    }
```
