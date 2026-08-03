from workers.planner.plan import ExecutionStep

from workers.executors.docker_executor import DockerExecutor
from workers.executors.models import DockerExecutionRequest
from workers.executors.workloads.workload import Workload

import time

class HTTPProbeWorkload(Workload):
    """Workload implementation for HTTP probe jobs."""

    def __init__(self):
        # DockerExecutor performs the actual execution.
        self.executor = DockerExecutor()

        # Stores the running container.
        self.container = None

    async def execute(self, step: ExecutionStep):

        # Build Docker execution request from the Job.
        request = DockerExecutionRequest(
            image="alpine:latest",
            command=["sh", "-c", "echo 'Started'; sleep 10; echo 'Completed'"],
            )

        # Delegate execution to DockerExecutor.
        self.container = await self.executor.create_container(request)
        start = time.perf_counter()
        await self.executor.wait(self.container, request.timeout_seconds)
        duration = time.perf_counter() - start
        result = await self.executor.collect_result(self.container)
        result.duration_seconds = duration
        
        await self.executor.remove_container(self.container)
        self.container = None  # Execution finished so clear the container id after removal.
        return result
    
    async def cancel(self) -> None:

        if self.container is None:
             return

        await self.executor.stop_container(self.container)
        await self.executor.remove_container(self.container)

        self.container = None