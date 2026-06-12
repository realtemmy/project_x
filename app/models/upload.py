import enum
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class ValidationStatus(str, enum.Enum):
    PENDING = "PENDING"
    PASSED = "PASSED"
    FAILED = "FAILED"


class Upload(Base):
    __tablename__ = "uploads"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    circular_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("circulars.id"), nullable=False, index=True)
    original_file_name: Mapped[str] = mapped_column(String, nullable=False)
    blob_path: Mapped[str] = mapped_column(String, nullable=False)
    uploaded_by: Mapped[str] = mapped_column(String, nullable=False)
    validation_status: Mapped[ValidationStatus] = mapped_column(Enum(ValidationStatus), nullable=False, default=ValidationStatus.PENDING)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    checksum: Mapped[str] = mapped_column(String, nullable=False, index=True)
    message: Mapped[str | None] = mapped_column(String, nullable=True)
