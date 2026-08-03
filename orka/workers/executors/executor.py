from abc import ABC, abstractmethod

from workers.executors.models import DockerExecutionRequest, ExecutionResult


class Executor(ABC):
    """
    Contract for all ORKA executors.

    An Executor knows how to execute a Job.

    Examples:
        - DockerExecutor
        - KubernetesExecutor
        - FirecrackerExecutor
    """

    @abstractmethod
    async def create_container(self, request: DockerExecutionRequest):
        pass

    @abstractmethod
    async def wait(self, container) -> dict:
        pass

    @abstractmethod
    async def collect_result(self, container) -> ExecutionResult:
        pass

    @abstractmethod
    async def stop_container(self, container) -> None:
        pass

    @abstractmethod
    async def remove_container(self, container) -> None:
        pass