import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timedelta
from app.database import async_session_maker
from app.models.monitor_lock import MonitorLock
from app.models.monitor_run import MonitorRun
from app.services.monitor_service import fetch_cbn_circulars
from app.services.circular_service import create_or_update_from_monitor, check_sla_breaches
from app.config import settings

scheduler = AsyncIOScheduler()

LOCK_NAME = "monitor_job_lock"
OWNER_ID = "instance_1" # In a real app, generate a unique ID per instance

async def acquire_lock(session: AsyncSession) -> bool:
    now = datetime.utcnow()
    # Clean up expired locks
    await session.execute(
        update(MonitorLock)
        .where(MonitorLock.lock_name == LOCK_NAME, MonitorLock.expires_at < now)
        .values(expires_at=now - timedelta(seconds=1)) # Just logically expiring it
    )
    
    result = await session.execute(select(MonitorLock).where(MonitorLock.lock_name == LOCK_NAME))
    lock = result.scalar_one_or_none()
    
    expires_at = now + timedelta(minutes=5)
    
    if not lock:
        new_lock = MonitorLock(
            lock_name=LOCK_NAME,
            owner_id=OWNER_ID,
            acquired_at=now,
            expires_at=expires_at,
            last_heartbeat_at=now
        )
        session.add(new_lock)
        try:
            await session.commit()
            return True
        except Exception:
            await session.rollback()
            return False
    elif lock.expires_at < now:
        lock.owner_id = OWNER_ID
        lock.acquired_at = now
        lock.expires_at = expires_at
        lock.last_heartbeat_at = now
        try:
            await session.commit()
            return True
        except Exception:
            await session.rollback()
            return False
            
    return False

async def release_lock(session: AsyncSession):
    result = await session.execute(select(MonitorLock).where(MonitorLock.lock_name == LOCK_NAME, MonitorLock.owner_id == OWNER_ID))
    lock = result.scalar_one_or_none()
    if lock:
        lock.expires_at = datetime.utcnow() - timedelta(seconds=1)
        await session.commit()

async def run_monitor_job():
    async with async_session_maker() as session:
        if not await acquire_lock(session):
            print("Could not acquire lock, skipping monitor run.")
            return
            
        run_record = MonitorRun(status="RUNNING")
        session.add(run_record)
        await session.commit()
        await session.refresh(run_record)
        
        try:
            # 1. Fetch
            metadata_list = await fetch_cbn_circulars()
            run_record.records_detected = len(metadata_list)
            
            # 2. Update DB
            if metadata_list:
                _, new_count = await create_or_update_from_monitor(session, metadata_list)
                run_record.new_records_created = new_count
                
            # 3. Check SLAs
            await check_sla_breaches(session)
            
            run_record.status = "COMPLETED"
        except Exception as e:
            run_record.status = "FAILED"
            run_record.error_message = str(e)
        finally:
            run_record.completed_at = datetime.utcnow()
            await session.commit()
            await release_lock(session)

def start_scheduler():
    scheduler.add_job(run_monitor_job, 'interval', minutes=settings.MONITOR_INTERVAL_MINUTES)
    scheduler.start()
