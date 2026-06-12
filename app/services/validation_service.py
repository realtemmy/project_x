from fastapi import UploadFile
from typing import List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.upload import Upload
from app.utils.hashing import compute_sha256

MAX_FILE_SIZE_MB = 50

class ValidationResult:
    def __init__(self, passed: bool, reasons: List[str], checksum: str):
        self.passed = passed
        self.reasons = reasons
        self.checksum = checksum

async def validate(file: UploadFile, session: AsyncSession) -> ValidationResult:
    reasons = []
    passed = True
    
    # 1. File Type Check (Magic bytes)
    await file.seek(0)
    magic_bytes = await file.read(4)
    if not magic_bytes.startswith(b'%PDF'):
        passed = False
        reasons.append("File is not a valid PDF document.")
    
    # 2. File Size Check
    await file.seek(0, 2) # Seek to end
    file_size = file.file.tell()
    await file.seek(0) # Reset to beginning
    if file_size > MAX_FILE_SIZE_MB * 1024 * 1024:
        passed = False
        reasons.append(f"File size exceeds maximum allowed of {MAX_FILE_SIZE_MB}MB.")
        
    # 3. Checksum & Duplicates Check
    checksum = await compute_sha256(file)
    
    query = select(Upload).where(Upload.checksum == checksum)
    result = await session.execute(query)
    duplicate = result.scalar_one_or_none()
    
    if duplicate:
        passed = False
        reasons.append(f"A file with this checksum has already been uploaded (Upload ID: {duplicate.id}).")
        
    return ValidationResult(passed=passed, reasons=reasons, checksum=checksum)
