from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.analytics import AnalyticsService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
def get_dashboard(request: Request, db: Session = Depends(get_db)):
    analytics = AnalyticsService(db)
    metrics = analytics.get_dashboard_metrics()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "request": request,
            "total_requests": metrics["total_requests"],
            "total_allowed": metrics["total_allowed"],
            "total_blocked": metrics["total_blocked"],
            "top_endpoints": metrics["top_endpoints"]
        }
    )
