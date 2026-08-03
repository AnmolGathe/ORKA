from abc import ABC, abstractmethod

from app.models.job import Job

from workers.planner.plan import ExecutionPlan, ExecutionStep


class Planner(ABC):
    """Contract for all ORKA execution planners """

    @abstractmethod
    async def build_plan(self, job: Job) -> ExecutionPlan:
        """Build an execution plan for the given job."""
        pass


class ExecutionPlanner(Planner):

    async def build_plan(self, job: Job) -> ExecutionPlan:
        """
        Build an execution plan from a job.
        """

        steps = [
            ExecutionStep(
                step_id=step["step_id"],
                workload_type=step["workload_type"],
                parameters=step["parameters"],
                depends_on=step["depends_on"],
            )
            for step in job.workflow["steps"]
        ]

        return ExecutionPlan(steps=steps)