import httpx
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.processing import Processing, AIStatus
from app.models.circular import Circular, CircularStatus
from app.config import settings

async def queue_processing(session: AsyncSession, circular_id: uuid.UUID, blob_path: str):
    # Call mock AI backend
    payload = {
        "circular_id": str(circular_id),
        "blob_path": blob_path
    }
    
    # Create Processing record
    proc_record = Processing(
        circular_id=circular_id,
        ai_status=AIStatus.QUEUED
    )
    session.add(proc_record)
    
    # Update Circular
    result = await session.execute(select(Circular).where(Circular.id == circular_id))
    circular = result.scalar_one()
    circular.status = CircularStatus.PROCESSING
    
    await session.commit()
    
    # Asynchronously call the mock AI endpoint (fire and forget for MVP or trigger background task)
    # Since FastAPI BackgroundTasks would be better, we will simulate it directly here for now
    try:
        async with httpx.AsyncClient() as client:
            await client.post(f"{settings.AI_BACKEND_URL}/process", json=payload, timeout=5.0)
    except Exception as e:
        print(f"Failed to queue AI processing: {e}")
        # Not failing the whole request, status remains QUEUED
