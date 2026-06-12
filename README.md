# CBN Circular Ingestion & AI Decomposition Platform

This is the FastAPI backend for the Central Bank of Nigeria (CBN) Circular Ingestion system.

## Overview
The platform monitors the CBN website for new circulars, provides a controlled workflow for users to upload protected PDFs, validates those PDFs, and securely stores them before queuing them for AI decomposition.

## Prerequisites
- Docker and Docker Compose
- Or Python 3.12+ for local development

## Running with Docker Compose
The easiest way to run the entire stack (FastAPI + PostgreSQL) is using Docker Compose.

```bash
docker-compose up --build
```
This will:
1. Start a PostgreSQL database instance.
2. Build the FastAPI application image.
3. Automatically run Alembic database migrations.
4. Start the FastAPI server on `http://localhost:8000`.

## Configuration
Environment variables are defined in the `docker-compose.yml` or can be overridden using a `.env` file (see `.env.example`).

## API Documentation
Once running, interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Components
- **Scheduler**: Automatically checks for new circulars (simulated).
- **Validation**: Checks file type (PDF magic bytes), size, and duplicate checksums.
- **Storage**: Integrates with Azure Blob Storage (uses local emulator settings by default).
- **AI Processing**: Exposes a mock `/api/mock-ai/process` endpoint to simulate AI decomposition.
- **Auth**: JWT-based authentication for upload and admin endpoints.

## Core API Endpoints

### Circulars
- `GET /api/circulars` - List all circulars (supports pagination and filtering).
- `GET /api/circulars/{id}` - Get circular details.
- `POST /api/circulars/{id}/queue-ai-processing` - Queue a validated circular for AI processing.
- `POST /api/circulars/{id}/retry-validation` - Retry validation for a failed circular.

### Upload
- `GET /api/circulars/{id}/upload-info` - Get metadata needed by the upload UI.
- `POST /api/circulars/{id}/upload` - Upload a PDF for a specific circular.

### Admin & Monitor
- `GET /api/admin/circulars/dashboard-summary` - Get dashboard counts and SLA breaches.
- `GET /api/monitor/status` - Check the status of the background monitoring scheduler.

### Auth
- `POST /api/auth/login` - Obtain a JWT access token. Use `username="admin"` and `password="secret"` for MVP.

## Architecture & Data Model
- **Circular**: Tracks circular metadata detected from the CBN listing page.
- **Upload**: Tracks uploaded PDF details and validation outcomes.
- **Processing**: Tracks AI decomposition status.
- **MonitorRun** & **MonitorLock**: Tracks scheduled monitoring activity and prevents duplicate monitor execution across multiple instances.
