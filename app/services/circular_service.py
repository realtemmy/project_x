import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta
from app.models.circular import Circular, CircularStatus
from app.config import settings

async def list_circulars(session: AsyncSession, page: int = 1, page_size: int = 20, status: Optional[CircularStatus] = None) -> tuple[List[Circular], int]:
    query = select(Circular)
    if status:
        query = query.where(Circular.status == status)
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar_one()

    # Apply pagination
    query = query.order_by(Circular.detected_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await session.execute(query)
    circulars = result.scalars().all()

    return list(circulars), total

async def get_circular(session: AsyncSession, circular_id: uuid.UUID) -> Optional[Circular]:
    result = await session.execute(select(Circular).where(Circular.id == circular_id))
    return result.scalar_one_or_none()

async def create_or_update_from_monitor(session: AsyncSession, metadata_list: List[dict]) -> tuple[int, int]:
    new_count = 0
    detected_count = len(metadata_list)
    for meta in metadata_list:
        # Check if exists by reference number
        result = await session.execute(select(Circular).where(Circular.reference_number == meta["reference_number"]))
        existing = result.scalar_one_or_none()
        
        if not existing:
            new_circular = Circular(
                title=meta["title"],
                reference_number=meta["reference_number"],
                publication_date=meta.get("publication_date"),
                source_url=meta["source_url"],
                pdf_url=meta.get("pdf_url"),
                status=CircularStatus.DETECTED
            )
            session.add(new_circular)
            new_count += 1
    
    await session.commit()
    return detected_count, new_count

async def check_sla_breaches(session: AsyncSession) -> int:
    sla_cutoff = datetime.utcnow() - timedelta(hours=settings.SLA_HOURS)
    
    # Find circulars awaiting upload that are past SLA
    query = select(Circular).where(
        Circular.status.in_([CircularStatus.AWAITING_UPLOAD, CircularStatus.EMAIL_SENT]),
        Circular.detected_at < sla_cutoff
    )
    result = await session.execute(query)
    breached = result.scalars().all()
    
    count = 0
    for circular in breached:
        circular.status = CircularStatus.SLA_BREACHED
        circular.updated_at = datetime.utcnow()
        count += 1
        
    if count > 0:
        await session.commit()
        
    return count
