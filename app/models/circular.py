import enum
import uuid
from datetime import date, datetime
from sqlalchemy import Column, String, DateTime, Enum, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class CircularStatus(str, enum.Enum):
    DETECTED = "DETECTED"
    AWAITING_UPLOAD = "AWAITING_UPLOAD"
    EMAIL_SENT = "EMAIL_SENT"
    UPLOADED = "UPLOADED"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    VALIDATED = "VALIDATED"
    PROCESSING = "PROCESSING"
    PROCESSED = "PROCESSED"
    FAILED = "FAILED"
    SLA_BREACHED = "SLA_BREACHED"


class Circular(Base):
    __tablename__ = "circulars"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String, nullable=False)
    reference_number: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    publication_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_url: Mapped[str] = mapped_column(String, nullable=False)
    pdf_url: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[CircularStatus] = mapped_column(Enum(CircularStatus), nullable=False, default=CircularStatus.DETECTED)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    message: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
