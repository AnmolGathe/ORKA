from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExecutionContext:
    """
    Shared runtime state for a single workflow execution.

    A new ExecutionContext is created for every Job execution and shared
    across all workflow steps.
    """

    artifacts: dict[str, Any] = field(default_factory=dict)