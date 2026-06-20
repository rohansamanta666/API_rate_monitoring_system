from sqlalchemy import Column, Integer, Float, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class AnalyticsSnapshot(Base):
    __tablename__ = "analytics_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    snapshot_time = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    total_requests = Column(Integer, default=0)
    total_blocked = Column(Integer, default=0)
    avg_latency = Column(Float, default=0.0)
