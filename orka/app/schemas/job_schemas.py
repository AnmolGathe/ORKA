"""
Job Schemas

What is this?
-------------
Schemas define the contract between external clients and ORKA.

They specify:
- What data clients can send.
- What data clients can receive.
- How incoming requests are validated.

Why does it exist?
------------------
ORM Models and API Contracts serve different purposes.

ORM Models:
    Represent database tables.

Schemas:
    Represent API request/response structures.

Keeping them separate prevents accidental exposure of
internal database fields through public APIs.

Who uses it?
------------
- FastAPI Routes (API Layer)
- Service Layer

Repository and Database layers should not depend on schemas.

What breaks if removed?
-----------------------
- No request validation.
- API contracts become unclear.
- Database models leak into API responses.
- Internal implementation becomes tightly coupled to external APIs.

Mental Model
------------
Client
   ↓
Schema Validation
   ↓
API Layer
   ↓
Service Layer
   ↓
Repository Layer
   ↓
PostgreSQL

Schemas act as the gatekeepers of incoming and outgoing data.

Quick Recall
------------
Schema = API Contract

ORM Model = Database Contract

Never expose ORM models directly to clients.
"""

from typing import Any
from pydantic import BaseModel, Field

from datetime import datetime
from uuid import UUID
from app.models.job import JobStatus, JobType


class JobStepRequest(BaseModel):
    """
    Request schema for a single workflow step.
    """

    step_id: str = Field(
        ...,
        description="Unique identifier for the workflow step."
    )

    workload_type: JobType = Field(
        ...,
        description="Type of workload/tool ORKA should execute."
    )

    parameters: dict[str, Any] = Field(
        default_factory=dict,
        description="Input parameters required by the workload."
    )

    depends_on: list[str] = Field(
        default_factory=list,
        description="Step_IDs of prerequisite workflow steps."
    )


class JobCreateRequest(BaseModel):
    """
    Request schema for job submission.
    """

    name: str = Field(
        ...,
        description="Human-readable name of the Job."
    )

    steps: list[JobStepRequest] = Field(
    ...,
    description="Workflow definition submitted for execution."
    )


class JobResponse(BaseModel):
    """
    Response schema returned after job operations.

    Exposes only the information clients need to track
    the submitted Job.
    """

    id: UUID

    name: str

    status: JobStatus

    created_at: datetime

    model_config = {
        "from_attributes": True
    }