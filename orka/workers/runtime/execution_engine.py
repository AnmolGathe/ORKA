"""
Execution Engine

What is this?
-------------
Executes an ExecutionPlan produced by a Planner.

Why does it exist?
------------------
The Execution Engine owns the orchestration of plan execution.

The Worker is responsible for:
    - receiving jobs
    - managing lifecycle
    - persistence
    - metrics

    The Execution Engine is responsible for:
        - executing plan steps
        - resolving workloads
        - coordinating execution

        This separation allows ORKA to support different planning strategies
        (AI, rule-based, templates, manual) while keeping execution independent
        of how the plan was created.

        Future Responsibilities
        -----------------------
        - Dependency-aware scheduling
        - Parallel execution
        - Retry policies
        - Timeouts
        - Cancellation
        - Artifact passing
        """

from pathlib import Path

from workers.planner.plan import ExecutionPlan, ExecutionStep
from workers.result_persistence import persist_artifacts
from workers.runtime.execution_context import ExecutionContext

from workers.executors.workloads.DockerWorkload import DockerWorkload        # as the runtime is DOcker

import time
import asyncio

class ExecutionEngine:

    def __init__(self, scheduler_cls):
        self.scheduler_cls = scheduler_cls

    async def _execute_step(self, job, context, step: ExecutionStep):
        # Resolve the workload runtime.
        workload = DockerWorkload()

        # Execute the workload for the current step.
        start = time.perf_counter()
        print(f"START  {step.step_id}  {start:.3f}")
        result = await workload.execute(context, step)

        print(f"{step.step_id} dependencies: {step.depends_on}")  # just check dependency.

        for dependency_id in step.depends_on:
            print(f"{step.step_id} <- {dependency_id}: "
                  f"{context.artifacts.get(dependency_id, [])}")

        # Collect files produced by the step and simply recodes the path in context.artifacts .
        artifacts_path = Path(context.workspace_path) / "artifacts" / step.step_id
        context.artifacts[step.step_id] = [ path for path in artifacts_path.iterdir() if path.is_file() ]
        # print(f"Artifacts for {step.step_id}: {context.artifacts[step.step_id]}") # temp debug log

        # Persist the execution result.
        await persist_artifacts(job, step.step_id, result)
        finish = time.perf_counter()
        print(f"FINISH {step.step_id}  {finish:.3f}  Duration: {finish - start:.3f}s")
        
        return step, result

    async def execute(self, job ,plan: ExecutionPlan):
        """
        Execute an ExecutionPlan.
        
        The scheduler determines which execution steps are ready, and all ready steps are executed concurrently before scheduling the next execution round.
        """
        if not plan.steps:
            raise ValueError(f"Execution plan for job {job.id} contains no steps.")

        scheduler = self.scheduler_cls(plan)  # create new instance of scheduler everytime execute() is called

        workspace_path = Path("workspace") / "jobs" / str(job.name)
        context = ExecutionContext(workspace_path=str(workspace_path))   # ExecutionContext instance
                                        # Every step executed by this engine receives the same ExecutionContext instance so they can exchange data.

        results = []
        
        engine_start = time.perf_counter()
        while ready_steps := scheduler.get_ready_steps():

            # Execute all ready steps concurrently.
            execution_results = await asyncio.gather(*(self._execute_step(job, context ,step) for step in ready_steps), return_exceptions=True)

            # Process the execution result of each ready step.
            for execution_result in execution_results:
                if isinstance(execution_result, Exception):
                    raise execution_result

                step, result = execution_result
                context.execution_results[step.step_id] = result # Store the step's execution result in the shared execution context.
                results.append(result)
                scheduler.mark_completed(step.step_id)
                
        print(f"Execution Time: {time.perf_counter() - engine_start:.3f}s")
        return results