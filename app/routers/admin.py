from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.dashboard import DashboardSummaryResponse
from app.models.circular import Circular, CircularStatus

router = APIRouter(prefix="/api/admin/circulars", tags=["Admin"])

@router.get("/dashboard-summary", response_model=DashboardSummaryResponse)
async def dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Total
    total_query = select(func.count(Circular.id))
    total = (await db.execute(total_query)).scalar_one()
    
    # Status Counts
    status_query = select(Circular.status, func.count(Circular.id)).group_by(Circular.status)
    status_results = await db.execute(status_query)
    status_counts = {status.name: count for status, count in status_results.all()}
    
    # SLA Breaches
    sla_breaches = status_counts.get(CircularStatus.SLA_BREACHED.name, 0)
    
    # Recent Detections (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_query = select(func.count(Circular.id)).where(Circular.detected_at >= seven_days_ago)
    recent = (await db.execute(recent_query)).scalar_one()
    
    return DashboardSummaryResponse(
        total_circulars=total,
        status_counts=status_counts,
        sla_breaches=sla_breaches,
        recent_detections=recent
    )
