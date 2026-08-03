from uuid import UUID

from fastapi import HTTPException, status

from app.repositories.job_repos import JobRepository
from typing import Any
from app.models.job import Job, JobStatus
from app.queue.producer import enqueue_job

from app.telemetry.api_metrics import jobs_submitted_total


class JobService:
    """Business workflows for Job operations."""

    def __init__(self, repository: JobRepository) -> None:
        self.repository = repository

    async def create_job(self, name: str, workflow: dict[str, Any]) -> Job:
        # Persist the job first so it becomes the source of truth.
        job = await self.repository.create_job(name, workflow)

        await self.repository.save()
        await self.repository.refresh(job)

        try:
            # Submit job for asynchronous execution.
            await enqueue_job(str(job.id))

            # Mark job as successfully queued.
            self.repository.update_job_status(job,JobStatus.QUEUED)

            await self.repository.save()  # commit
            jobs_submitted_total.inc()  # After the job is successfully saved (not before), increment the  metric .

        except Exception:
         # If Redis is unavailable, keep the job in PENDING state.
         # This allows future recovery/requeue mechanisms.
            pass

        await self.repository.refresh(job) # sync i.e. reload the latest commited job
        return job

    async def get_job(self, job_id: UUID) -> Job:
        """Retrieve a job or raise 404."""

        job = await self.repository.get_job_by_id(job_id)

        if job is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )

        return job