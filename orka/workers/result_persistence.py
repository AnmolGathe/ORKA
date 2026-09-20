
from pathlib import Path
import json

from app.models.job import Job
from workers.executors.models import ExecutionResult


async def persist_artifacts(job: Job, step_id: str, result: ExecutionResult) -> None:
    # Directory for this step's results.
    results_dir = Path("workspace") / "jobs" / str(job.name) / "results" / step_id
    results_dir.mkdir(parents=True, exist_ok=True)

    # Store stdout, stderr, and metadata.
    (results_dir / "stdout.txt").write_text(result.stdout, encoding="utf-8")
    (results_dir / "stderr.txt").write_text(result.stderr, encoding="utf-8")

    metadata = {
        "job_id": str(job.id),
        "step_id": step_id,
        "success": result.success,
        "exit_code": result.exit_code,
        "duration_seconds": result.duration_seconds,
    }

    (results_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8",
    )