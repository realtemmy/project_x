import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import math
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.circular import CircularListResponse, CircularDetailResponse
from app.schemas import PaginatedResponse
from app.models.circular import CircularStatus, Circular
from app.services import circular_service, ai_service

router = APIRouter(prefix="/api/circulars", tags=["Circulars"])

@router.get("", response_model=PaginatedResponse[CircularListResponse])
async def list_circulars(
    status: Optional[CircularStatus] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
    # Could require auth here, depending on how public this is
):
    circulars, total = await circular_service.list_circulars(db, page, page_size, status)
    
    total_pages = math.ceil(total / page_size) if page_size else 0
    
    return PaginatedResponse(
        items=circulars,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )

@router.get("/{id}", response_model=CircularDetailResponse)
async def get_circular(id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    circular = await circular_service.get_circular(db, id)
    if not circular:
        raise HTTPException(status_code=404, detail="Circular not found")
    return circular

@router.post("/{id}/queue-ai-processing")
async def queue_ai_processing(
    id: uuid.UUID, 
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    circular = await circular_service.get_circular(db, id)
    if not circular:
        raise HTTPException(status_code=404, detail="Circular not found")
        
    if circular.status != CircularStatus.VALIDATED:
        raise HTTPException(status_code=409, detail=f"Circular must be VALIDATED to queue AI processing, currently {circular.status}")
    
    # In a real scenario, we'd fetch the Upload record to get the blob_path
    # For MVP, just using a dummy path to pass to mock AI
    await ai_service.queue_processing(db, id, "dummy_blob_path")
    
    return {"message": "Processing queued successfully"}

@router.post("/{id}/retry-validation")
async def retry_validation(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    circular = await circular_service.get_circular(db, id)
    if not circular:
        raise HTTPException(status_code=404, detail="Circular not found")
        
    if circular.status != CircularStatus.VALIDATION_FAILED:
        raise HTTPException(status_code=409, detail="Can only retry validation for VALIDATION_FAILED circulars")
        
    # In a real scenario we'd re-fetch the blob and run validation logic.
    # We will simulate setting it back to AWAITING_UPLOAD for retry
    circular.status = CircularStatus.AWAITING_UPLOAD
    await db.commit()
    
    return {"message": "Reset circular for re-upload"}
