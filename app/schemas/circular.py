from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date, datetime
import uuid
from app.models.circular import CircularStatus


class CircularBase(BaseModel):
    title: str
    reference_number: str
    publication_date: Optional[date]
    status: CircularStatus
    detected_at: datetime


class CircularListResponse(CircularBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)


class CircularDetailResponse(CircularBase):
    id: uuid.UUID
    source_url: str
    pdf_url: Optional[str]
    message: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
