from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime
from typing import Optional
from app.models.upload import ValidationStatus


class UploadInfoResponse(BaseModel):
    circular_id: uuid.UUID
    title: str
    reference_number: str
    expected_file_extension: str = "pdf"


class UploadResponse(BaseModel):
    id: uuid.UUID
    circular_id: uuid.UUID
    original_file_name: str
    validation_status: ValidationStatus
    message: Optional[str]
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)
