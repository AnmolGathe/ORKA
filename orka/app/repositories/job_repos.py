#job_repos.py
from uuid import UUID
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from typing import Any
from app.models.job import Job, JobStatus

class JobRepository:
    """Database access layer for Job entities."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_job(self, name: str, workflow: dict[str, Any]) -> Job:
        """Create a job within the current transaction."""

        job = Job(name=name, workflow=workflow)

        self.session.add(job)

        # Push INSERT to PostgreSQL without committing (i.e. Keeps the transaction open).
        await self.session.flush()

        return job

    async def save(self) -> None:
        """Commit current transaction."""

        await self.session.commit()

    async def rollback(self) -> None:
        """Rollback current transaction."""

        await self.session.rollback()

    async def refresh(self, job: Job) -> None:
        """Reload entity from database."""

        await self.session.refresh(job)

    async def get_job_by_id(self, job_id: UUID) -> Job | None:
        """Fetch a job by its ID."""

        statement = select(Job).where(Job.id == job_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    def update_job_status(self,job: Job,status: JobStatus) -> None:
        """ State Mutation i.e. just update the status to latest status"""
        job.status = status

    def mark_started(self, job: Job) -> None:
        job.started_at = datetime.now(UTC)

    def mark_completed(self, job: Job) -> None:
        job.completed_at = datetime.now(UTC)

    def mark_failed(self, job: Job) -> None:
        job.completed_at = datetime.now(UTC)  # Notice: FAILED jobs are completed. It just ended unsuccessfully.