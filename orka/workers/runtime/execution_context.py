from dataclasses import dataclass, field
from typing import Any

from workers.executors.models import ExecutionResult


@dataclass
class ExecutionContext:
    """
    Shared runtime state for a single workflow execution.

    A new ExecutionContext is created for every Job execution and shared
    across all workflow steps.
    """

    workspace_path: str
    execution_results: dict[str, ExecutionResult] = field(default_factory=dict)
    artifacts: dict[str, list[Any]] = field(default_factory=dict)

