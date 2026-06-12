import uuid
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.circular import Circular, CircularStatus
from app.models.upload import Upload, ValidationStatus
from app.services.validation_service import validate
from app.services.storage_service import upload_blob
from app.services.notification_service import send_validation_failure_notice
from datetime import datetime

async def handle_upload(session: AsyncSession, circular_id: uuid.UUID, file: UploadFile, user: str) -> Upload:
    # 1. Fetch circular
    result = await session.execute(select(Circular).where(Circular.id == circular_id))
    circular = result.scalar_one_or_none()
    
    if not circular:
        raise HTTPException(status_code=404, detail="Circular not found")
        
    if circular.status not in [CircularStatus.AWAITING_UPLOAD, CircularStatus.EMAIL_SENT, CircularStatus.VALIDATION_FAILED, CircularStatus.SLA_BREACHED]:
        raise HTTPException(status_code=409, detail=f"Cannot upload to circular in state: {circular.status}")

    # 2. Validate
    val_result = await validate(file, session)
    
    # Create Upload record
    upload_record = Upload(
        circular_id=circular.id,
        original_file_name=file.filename or "document.pdf",
        blob_path="", # Will update if passed
        uploaded_by=user,
        checksum=val_result.checksum,
        validation_status=ValidationStatus.PASSED if val_result.passed else ValidationStatus.FAILED,
        message="; ".join(val_result.reasons) if not val_result.passed else None
    )
    
    if val_result.passed:
        # Upload to blob storage
        blob_path = await upload_blob(file, circular.id, upload_record.id)
        upload_record.blob_path = blob_path
        
        # Update circular status
        circular.status = CircularStatus.VALIDATED
        circular.updated_at = datetime.utcnow()
    else:
        circular.status = CircularStatus.VALIDATION_FAILED
        circular.updated_at = datetime.utcnow()
        await send_validation_failure_notice(circular, val_result.reasons)
        
    session.add(upload_record)
    await session.commit()
    await session.refresh(upload_record)
    
    return upload_record
