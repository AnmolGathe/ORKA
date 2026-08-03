import asyncio

from app.core.config import settings

from app.db.session import SessionLocal
from app.repositories.job_repos import JobRepository

from workers.runtime.job_loader import load_job
from workers.runtime.lifecycle import (mark_job_completed, mark_job_running, mark_job_failed,mark_job_timed_out)
from workers.runtime.queue_consumer import consume_job
from workers.runtime.execution_engine import ExecutionEngine

import time
from app.telemetry.worker_metrics import (job_execution_duration_seconds)
from prometheus_client import start_http_server

from app.telemetry.logging import (configure_logging,get_logger)

from workers.planner.planner_interface import ExecutionPlanner
from workers.executors.bootstrap import bootstrap_workloads
from workers.executors.registry import registry

from workers.scheduler.DAG_scheduler import DAGScheduler



configure_logging("orka-worker")
start_http_server(settings.WORKER_METRICS_PORT)
logger = get_logger(__name__)

# Tracks currently running workloads by Job ID.
running_workloads = {}

async def worker() -> None:
    """Main worker loop."""


    planner = ExecutionPlanner()
    execution_engine = ExecutionEngine(registry, DAGScheduler) # dependency injection

    bootstrap_workloads()  # Register all supported workloads before consuming jobs.
    logger.info("Worker started")

    while True:
        job_id = await consume_job()

        async with SessionLocal() as session:

            repository = JobRepository(session)

            # Load job metadata from PostgreSQL.
            job = await load_job(repository,job_id) # Loading job...

            # Ignore orphaned queue entries.
            if job is None:
                """Skip if a queued job no longer exists."""
                continue

            start_time = time.perf_counter()  # Job duration metric timer start.
            # logger.info(f"execution of job {job.id} STARTED")

            try:
                await mark_job_running(repository,job)        # Starting the execution

                plan = await planner.build_plan(job)

                # temp log
                # logger.info("Execution plan: %s", plan)

                results = await execution_engine.execute(job, plan)
                total_steps = len(results)
                successful_steps = sum(result.success for result in results)
                failed_steps = total_steps - successful_steps

                logger.info("\n"
                    "\nExecution Summary\n"
                    "-----------------\n"
                    "Steps Executed : %d\n"
                    "Succeeded      : %d\n"
                    "Failed         : %d\n",
                    total_steps,
                    successful_steps,
                    failed_steps,
                )

                job_duration = time.perf_counter() - start_time

                await mark_job_completed(repository,job) # Mark Execution Complete
                # logger.info(f"Job {job.id} completed")

                # except asyncio.TimeoutError:
                    #     await workload.cancel()
                    #     await mark_job_timed_out(repository, job)   # Mark Timeout
                    #     logger.warning("Job %s timed out.", job.id)

            except Exception as exc:

                await mark_job_failed(repository,job)       # Mark exc failed
                logger.exception(f"Job {job.id} failed: {exc}")

            finally:
                # Remove the completed workload from the runtime registry.
                running_workloads.pop(job.id, None)

                # Publish execution duration metric.
                if "result" in locals():
                    job_execution_duration_seconds.observe(job_duration)

async def cancel_job(job_id) -> bool:
    """Cancel a running workload."""

    workload = running_workloads.get(job_id)

    if workload is None:
        return False

    await workload.cancel()

    return True

if __name__ == "__main__":
    asyncio.run(worker())