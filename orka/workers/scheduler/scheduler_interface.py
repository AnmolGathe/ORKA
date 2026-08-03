"""
Scheduler

What is this?
-------------
Determines the execution order of steps within an ExecutionPlan.

Why does it exist?
------------------
The Scheduler is responsible for deciding which steps are ready to execute
based on the scheduling strategy.

The Execution Engine is responsible for:
    - executing workloads
    - persisting artifacts
    - coordinating execution

    The Scheduler is responsible for:
        - determining execution order
        - tracking scheduling state
        - resolving step dependencies
        - exposing ready-to-run steps

        This separation allows ORKA to support different scheduling strategies
        (sequential, DAG-based, distributed, etc.) without changing the
        Execution Engine.

        Future Implementations
        ----------------------
        - Sequential Scheduler
        - DAG Scheduler
        - Temporal Scheduler
        - Argo Scheduler
        """

from abc import ABC, abstractmethod

from workers.planner.plan import ExecutionPlan, ExecutionStep


class Scheduler(ABC):
    def __init__(self, plan: ExecutionPlan):
        self.plan = plan


    @abstractmethod
    def get_ready_steps(self) -> list[ExecutionStep]:
        pass

    @abstractmethod
    def mark_completed(self, step_id: str) -> None:
        pass

    @abstractmethod
    def mark_failed(self, step_id: str) -> None:
        pass