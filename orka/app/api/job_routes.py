"""
Job Routes

What is this?
-------------
Defines HTTP endpoints related to Job operations.

Why does it exist?
------------------
Routes are the entry point into ORKA.

Their responsibility is limited to:

- Receiving HTTP requests
- Validating request schemas
- Calling services
- Returning response schemas

Routes should not contain:
- Business Logic
- SQL Queries
- Repository Operations

Mental Model
------------
Client
   ↓
Route
   ↓
Service
   ↓
Repository
   ↓
PostgreSQL

Quick Recall
------------
Routes handle HTTP.
Services handle business logic.
Repositories handle database access.
"""

from fastapi import APIRouter, Depends, status
from uuid import UUID
from app.api.service_providers import get_job_service
from app.schemas.job_schemas import (
    JobCreateRequest,
    JobResponse,
)
from app.services.job_service import JobService

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_job(
    request: JobCreateRequest,
    service: JobService = Depends(get_job_service),
) -> JobResponse:
    """
    Create a new job.

    Flow:
        Request
            ↓
        JobService
            ↓
        JobRepository
            ↓
        PostgreSQL
            ↓
        JobResponse
    """

    job = await service.create_job(
    name=request.name,
    workflow={
        "steps": [step.model_dump(mode="json") for step in request.steps]
    },
)

    return JobResponse.model_validate(job)


@router.get(
    "/{job_id}",
    response_model=JobResponse,
)
async def get_job(
    job_id: UUID,
    service: JobService = Depends(get_job_service),
) -> JobResponse:
    """
    Retrieve a job by its ID.

    Flow:
        Job ID
            ↓
        Service
            ↓
        Repository
            ↓
        PostgreSQL
            ↓
        JobResponse
    """

    job = await service.get_job(job_id)

    return JobResponse.model_validate(job)