# RateGuard

RateGuard is a Distributed API Rate Monitoring and Rate Limiting System. It acts as an API gateway built with FastAPI, PostgreSQL, and Redis, designed to demonstrate distributed-system concepts.

## Features
- **API Key Management**: Create and manage API keys for your applications.
- **Rate Limiting**: Enforce Requests Per Minute (RPM), Requests Per Hour (RPH), and Burst Limits using a Redis-backed Token Bucket algorithm.
- **Analytics & Monitoring**: Intercepts requests, logs metrics, and provides an analytics dashboard to view traffic and blocked requests.

## Setup Instructions

### Prerequisites
- Python 3.12+
- PostgreSQL
- Redis

### Installation

1. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy the environment variables:
```bash
cp .env.example .env
```
Update the `.env` file with your PostgreSQL and Redis connection strings.

4. Run database migrations:
```bash
alembic upgrade head
```

5. Run the development server:
```bash
uvicorn app.main:app --reload
```
