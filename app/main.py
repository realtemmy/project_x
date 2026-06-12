from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import engine
from app.services.scheduler_service import start_scheduler
from app.routers import circulars, upload, admin, monitor, auth, mock_ai
from app.exceptions import register_exception_handlers

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    await engine.dispose()

app = FastAPI(
    title="CBN Circular Ingestion & AI Decomposition Platform",
    description="API for ingesting, validating, and decomposing CBN circulars.",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(circulars.router)
app.include_router(upload.router)
app.include_router(admin.router)
app.include_router(monitor.router)
app.include_router(auth.router)
app.include_router(mock_ai.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
