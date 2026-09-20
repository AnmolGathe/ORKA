import asyncio
from pathlib import Path

import docker

from workers.executors.executor import Executor
from workers.executors.models import DockerExecutionRequest, ExecutionResult


class DockerExecutor(Executor):
    """Performs Docker-specific execution operations."""

    def __init__(self):
        # Connect to the local Docker Engine.
        self.client = docker.from_env()

    async def create_container(self, request: DockerExecutionRequest):
        
        # Mount the workflow artifact directory into the container.
        artifacts_path = Path(request.workspace_path) / "artifacts"
        current_step_path = artifacts_path / request.step_id
        current_step_path.mkdir(parents=True, exist_ok=True)
        
        # artifacts_path = Path(request.workspace_path) / "artifacts" / request.step_id
        # artifacts_path.mkdir(parents=True, exist_ok=True)

        # Launch a Docker container.
        return await asyncio.to_thread(
                self.client.containers.run,
                image=request.image,
                command=request.command,
                volumes={                     # Every step can read upstream artifacts through /workspace/<step_id>/..., but can write only to its own artifact directory.
                    str(artifacts_path.resolve()): {"bind": "/workspace", "mode": "ro"},                         
                    str(current_step_path.resolve()): {"bind": f"/workspace/{request.step_id}", "mode": "rw"},
                        },
                detach=True,
                remove=False,
                )

    async def wait(self, container, timeout_seconds: int) -> dict:
         # Wait for the container to finish execution.
         return await asyncio.wait_for(asyncio.to_thread(container.wait), timeout=timeout_seconds)

    async def collect_result(self, container) -> ExecutionResult:

        # Read container stdout.
        stdout = await asyncio.to_thread(
            container.logs,
            stdout=True,
            stderr=False,
        )

        # Read container stderr.
        stderr = await asyncio.to_thread(
            container.logs,
            stdout=False,
            stderr=True,
        )

        # Convert Docker byte output into strings.
        stdout = stdout.decode()
        stderr = stderr.decode()

        # Refresh container metadata.
        await asyncio.to_thread(container.reload)

        # Read the exit code.
        exit_code = container.attrs["State"]["ExitCode"]

        # Build execution result.
        return ExecutionResult(
            success=exit_code == 0,
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            duration_seconds=0,      # Worker sets the actual duration.
        )

    async def stop_container(self, container) -> None:
        # Stop a running container.
        await asyncio.to_thread(container.stop)

    async def remove_container(self, container) -> None:
        # Remove the container from Docker.
        await asyncio.to_thread(container.remove, force=True)