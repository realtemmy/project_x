import hashlib
from fastapi import UploadFile

async def compute_sha256(file: UploadFile) -> str:
    sha256_hash = hashlib.sha256()
    # Read in chunks to avoid loading large files into memory
    await file.seek(0)
    while chunk := await file.read(8192):
        sha256_hash.update(chunk)
    await file.seek(0)
    return sha256_hash.hexdigest()
