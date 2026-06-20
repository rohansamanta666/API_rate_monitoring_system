from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.auth.routes import router as auth_router
from app.routes.api_keys import router as api_keys_router
from app.routes.dashboard import router as dashboard_router
from app.middleware.rate_limit import RateLimitMiddleware

app = FastAPI(title="RateGuard API", description="Distributed API Rate Monitoring and Rate Limiting System")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.add_middleware(RateLimitMiddleware)

app.include_router(auth_router)
app.include_router(api_keys_router)
app.include_router(dashboard_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to RateGuard API"}
