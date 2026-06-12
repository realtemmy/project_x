import asyncio
import uuid
from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import async_session_maker
from app.models.processing import Processing, AIStatus
from app.models.circular import Circular, CircularStatus
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/api/mock-ai", tags=["Mock AI"])

class ProcessRequest(BaseModel):
    circular_id: uuid.UUID
    blob_path: str

async def simulate_processing(circular_id: uuid.UUID):
    await asyncio.sleep(5) # Simulate processing delay
    
    async with async_session_maker() as session:
        # Update processing record
        result = await session.execute(select(Processing).where(Processing.circular_id == circular_id))
        proc_record = result.scalar_one_or_none()
        
        if proc_record:
            proc_record.ai_status = AIStatus.COMPLETED
            proc_record.processed_at = datetime.utcnow()
            proc_record.output_location = f"dummy_json_output/{circular_id}.json"
        
        # Update circular record
        circ_result = await session.execute(select(Circular).where(Circular.id == circular_id))
        circular = circ_result.scalar_one_or_none()
        
        if circular:
            circular.status = CircularStatus.PROCESSED
            circular.updated_at = datetime.utcnow()
            
        await session.commit()

@router.post("/process")
async def process_document(req: ProcessRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(simulate_processing, req.circular_id)
    return {"status": "accepted"}
