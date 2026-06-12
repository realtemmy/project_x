from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime
from typing import Optional
from app.models.processing import AIStatus


class ProcessingResponse(BaseModel):
    id: uuid.UUID
    circular_id: uuid.UUID
    ai_status: AIStatus
    output_location: Optional[str]
    processed_at: Optional[datetime]
    error: Optional[str]

    model_config = ConfigDict(from_attributes=True)
