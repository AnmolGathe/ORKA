from pathlib import Path
import json

from app.models.job import Job
from workers.executors.models import ExecutionResult

async def persist_artifacts(job: Job, result: ExecutionResult) -> None:

    # Directory for this job's artifacts.
    job_dir = Path("workspace") / "jobs" / str(job.name)
    # Create the directory if it doesn't exist.
    job_dir.mkdir(parents=True, exist_ok=True)

    # store stdout and sterr and metadata
    (job_dir / "stdout.txt").write_text(result.stdout, encoding="utf-8")
    (job_dir / "stderr.txt").write_text(result.stderr, encoding="utf-8")
    metadata = {
    "job_id": str(job.id),
    "success": result.success,
    "exit_code": result.exit_code,
    "duration_seconds": result.duration_seconds,
    }
    (job_dir / "metadata.json").write_text(json.dumps(metadata, indent=4), encoding="utf-8")


    # Persist execution metadata.
    (job_dir / "metadata.json").write_text(json.dumps(metadata, indent=4))
