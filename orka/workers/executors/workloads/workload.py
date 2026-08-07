from abc import ABC, abstractmethod

from workers.planner.plan import ExecutionStep
from workers.runtime.execution_context import ExecutionContext
from workers.executors.models import ExecutionResult


class Workload(ABC):

    @abstractmethod
    async def execute(self, context: ExecutionContext, step: ExecutionStep) -> ExecutionResult:
        """Execute the workload."""
        pass

    @abstractmethod
    async def cancel(self) -> None:
        """Cancel a running workload."""
        pass

# Why another interface?

# You already have
#       Executor
# which knows
#       How to execute.

# Now you need
#       Workload
# which knows
#       What to execute.

# Flow

# Job
#  │
#  ▼
# Workload
#  │
#  ▼
# Executor
#  │
#  ▼
# Docker