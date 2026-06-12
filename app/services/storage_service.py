from azure.storage.blob.aio import BlobServiceClient
from app.config import settings
from fastapi import UploadFile
import uuid
import os

async def get_blob_service_client() -> BlobServiceClient:
    return BlobServiceClient.from_connection_string(settings.AZURE_STORAGE_CONNECTION_STRING)

async def upload_blob(file: UploadFile, circular_id: uuid.UUID, upload_id: uuid.UUID) -> str:
    blob_service_client = await get_blob_service_client()
    container_client = blob_service_client.get_container_client(settings.AZURE_STORAGE_CONTAINER)
    
    # Ensure container exists (in production, might be better done at startup)
    if not await container_client.exists():
        await container_client.create_container()
        
    original_filename = file.filename or "document.pdf"
    blob_name = f"circulars/{circular_id}/{upload_id}/{original_filename}"
    
    blob_client = container_client.get_blob_client(blob_name)
    
    await file.seek(0)
    await blob_client.upload_blob(file.file, overwrite=True)
    
    await blob_service_client.close()
    
    return blob_name

async def delete_blob(blob_path: str):
    blob_service_client = await get_blob_service_client()
    blob_client = blob_service_client.get_blob_client(container=settings.AZURE_STORAGE_CONTAINER, blob=blob_path)
    if await blob_client.exists():
        await blob_client.delete_blob()
    await blob_service_client.close()
