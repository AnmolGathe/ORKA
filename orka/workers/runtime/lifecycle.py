from app.models.job import JobStatus
from app.repositories.job_repos import JobRepository

from app.telemetry.logging import get_logger
from app.telemetry.worker_metrics import (
    jobs_running,
    jobs_completed_total,
    jobs_failed_total,
    jobs_timed_out_total,
)

logger = get_logger(__name__)


async def mark_job_running(repository: JobRepository, job) -> None:
    """
    Transition a job into RUNNING state.
    """

    repository.update_job_status(job, JobStatus.RUNNING)
    repository.mark_started(job)

    await repository.save()

    jobs_running.inc()

    logger.info(f"Job {job.id} entered RUNNING state")


async def mark_job_completed(repository: JobRepository, job) -> None:
    """
    Transition a job into COMPLETED state.
    """

    repository.update_job_status(job, JobStatus.COMPLETED)
    repository.mark_completed(job)

    await repository.save()

    jobs_running.dec()
    jobs_completed_total.inc()

    logger.info(f"Job {job.id} entered COMPLETED state")


async def mark_job_failed(repository: JobRepository, job) -> None:
    """
    Transition a job into FAILED state.
    """

    repository.update_job_status(job, JobStatus.FAILED)
    repository.mark_failed(job)

    await repository.save()

    jobs_running.dec()
    jobs_failed_total.inc()

    logger.info(f"Job {job.id} entered FAILED state")


async def mark_job_timed_out(repository: JobRepository, job) -> None:
    """
    Transition a job into TIMED_OUT state.
    """

    repository.update_job_status(job, JobStatus.TIMED_OUT)

    # Reuse the existing completion bookkeeping.
    repository.mark_failed(job)

    await repository.save()

    jobs_running.dec()
    jobs_timed_out_total.inc()

    logger.info(f"Job {job.id} entered TIMED_OUT state")