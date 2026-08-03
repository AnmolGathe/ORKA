from dataclasses import dataclass, field
from typing import Any
from app.models.job import JobType

@dataclass(slots=True, frozen=True)
class ExecutionStep:
    """
    Represents a single workload within an execution plan.
    """

    step_id: str
    workload_type: JobType
    parameters: dict[str, Any] = field(default_factory=dict)
    depends_on: list[str] = field(default_factory=list)


@dataclass(slots=True, frozen=True)
class ExecutionPlan:
    """
    Represents the execution plan for a job.
    """

    steps: list[ExecutionStep]