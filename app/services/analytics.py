from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.log import RequestLog

class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def get_dashboard_metrics(self):
        total_requests = self.db.query(func.count(RequestLog.id)).scalar() or 0
        total_blocked = self.db.query(func.count(RequestLog.id)).filter(RequestLog.was_blocked == True).scalar() or 0
        total_allowed = total_requests - total_blocked
        
        top_endpoints_query = self.db.query(
            RequestLog.endpoint, 
            func.count(RequestLog.id).label('count')
        ).group_by(RequestLog.endpoint).order_by(func.count(RequestLog.id).desc()).limit(5).all()
        
        top_endpoints = [{"endpoint": row[0], "count": row[1]} for row in top_endpoints_query]

        return {
            "total_requests": total_requests,
            "total_allowed": total_allowed,
            "total_blocked": total_blocked,
            "top_endpoints": top_endpoints
        }
