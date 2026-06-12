import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.upload import UploadInfoResponse, UploadResponse
from app.services import circular_service, upload_service
from app.models.circular import CircularStatus

router = APIRouter(prefix="/api/circulars", tags=["Upload"])

@router.get("/{id}/upload-info", response_model=UploadInfoResponse)
async def get_upload_info(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    circular = await circular_service.get_circular(db, id)
    if not circular:
        raise HTTPException(status_code=404, detail="Circular not found")
        
    return UploadInfoResponse(
        circular_id=circular.id,
        title=circular.title,
        reference_number=circular.reference_number
    )

@router.post("/{id}/upload", response_model=UploadResponse)
async def upload_pdf(
    id: uuid.UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        upload_record = await upload_service.handle_upload(
            session=db,
            circular_id=id,
            file=file,
            user=current_user["username"]
        )
        return upload_record
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
