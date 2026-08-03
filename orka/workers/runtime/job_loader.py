from uuid import UUID

from app.models.job import Job
from app.repositories.job_repos import JobRepository


async def load_job(
    repository: JobRepository,
    job_id: str,
) -> Job | None:
    """Load a job from PostgreSQL."""

    return await repository.get_job_by_id(
        UUID(job_id)
    )