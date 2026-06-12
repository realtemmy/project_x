from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi import FastAPI

class CircularNotFoundException(Exception):
    def __init__(self, circular_id: str):
        self.circular_id = circular_id

class DuplicateUploadException(Exception):
    def __init__(self, circular_id: str, checksum: str):
        self.circular_id = circular_id
        self.checksum = checksum

class InvalidCircularStateException(Exception):
    def __init__(self, circular_id: str, status: str):
        self.circular_id = circular_id
        self.status = status

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(CircularNotFoundException)
    async def circular_not_found_handler(request: Request, exc: CircularNotFoundException):
        return JSONResponse(
            status_code=404,
            content={"error": "CIRCULAR_NOT_FOUND", "detail": f"Circular {exc.circular_id} not found."}
        )

    @app.exception_handler(DuplicateUploadException)
    async def duplicate_upload_handler(request: Request, exc: DuplicateUploadException):
        return JSONResponse(
            status_code=409,
            content={"error": "DUPLICATE_UPLOAD", "detail": f"A file with checksum {exc.checksum} has already been uploaded.", "circular_id": exc.circular_id}
        )

    @app.exception_handler(InvalidCircularStateException)
    async def invalid_circular_state_handler(request: Request, exc: InvalidCircularStateException):
        return JSONResponse(
            status_code=409,
            content={"error": "INVALID_STATE", "detail": f"Operation not allowed in current state: {exc.status}", "circular_id": exc.circular_id}
        )
