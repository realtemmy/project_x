from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.schemas.monitor import MonitorStatusResponse
from app.models.monitor_run import MonitorRun

router = APIRouter(prefix="/api/monitor", tags=["Monitor"])

@router.get("/status", response_model=MonitorStatusResponse)
async def get_monitor_status(db: AsyncSession = Depends(get_db)):
    # Get latest run
    query = select(MonitorRun).order_by(MonitorRun.started_at.desc()).limit(1)
    result = await db.execute(query)
    last_run = result.scalar_one_or_none()
    
    # In a real setup, we would query the APScheduler to get the exact next run time.
    # For MVP, we'll omit the precise next run time or compute it roughly.
    
    if not last_run:
        return MonitorStatusResponse(
            is_running=False,
            last_run_time=None,
            last_run_status=None,
            last_run_errors=None,
            next_scheduled_run=None
        )
        
    return MonitorStatusResponse(
        is_running=(last_run.status == "RUNNING"),
        last_run_time=last_run.started_at,
        last_run_status=last_run.status,
        last_run_records_detected=last_run.records_detected,
        last_run_errors=last_run.error_message,
        next_scheduled_run=None # Placeholder
    )
