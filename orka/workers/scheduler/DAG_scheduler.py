from collections import deque

from workers.scheduler.scheduler_interface import Scheduler
from workers.planner.plan import ExecutionPlan, ExecutionStep

class DAGScheduler(Scheduler):

    def __init__(self, plan: ExecutionPlan):
        super().__init__(plan)  

        # Map each step ID to its ExecutionStep for O(1) lookup during scheduling.
        self._steps: dict[str, ExecutionStep] = {}  

        # Maps each step to the set of steps it depends on.
        self._incoming: dict[str, set[str]] = {}
        # Maps each step to the set of steps that depend on it.
        self._outgoing: dict[str, set[str]] = {}    

        # Store steps that are ready for execution.
        self._ready: deque[str] = deque()
        # Store completed step IDs.
        # self._completed: set[str] = set() 

        self._build_graph()
        self._validate_acyclic()
        self._initialize_ready_steps()  


    def _build_graph(self) -> None:
        # Register execution steps and initialize incoming and outgoing dependency maps.
        for step in self.plan.steps:
            if step.step_id in self._steps:
                raise ValueError(f"Duplicate step ID: {step.step_id}")   

            self._steps[step.step_id] = step
            self._incoming[step.step_id] = set(step.depends_on)
            self._outgoing[step.step_id] = set() 

        # Add each step ID to the outgoing dependencies of its prerequisite steps.
        for step in self.plan.steps:
            for dependency in step.depends_on:
                if dependency not in self._steps:
                    raise ValueError(f"Step '{step.step_id}' depends on unknown step '{dependency}'.")
                if dependency == step.step_id:
                    raise ValueError(f"Step '{step.step_id}' cannot depend on itself.")  

                self._outgoing[dependency].add(step.step_id) 

    def _validate_acyclic(self) -> None: # Kahn's algorithm
        remaining_dependencies = {step_id: len(dependencies) for step_id, dependencies in self._incoming.items()} # count and store how many dependencies for each step, are still unresolved
        ready = deque(step_id for step_id, count in remaining_dependencies.items() if count == 0) # # Initialize the queue with all steps that have no unresolved dependencies.  

        processed_steps = 0 # We're going to count how many nodes we successfully remove from the graph.    

        # Remove dependency edges until no more ready steps remain.
        while ready:
            step_id = ready.popleft() # # Remove the next ready step from the queue.
            processed_steps += 1    

            # Remove the current step from the remaining dependencies of its dependent steps.
            for dependent_step_id in self._outgoing[step_id]:
                remaining_dependencies[dependent_step_id] -= 1  

                # Add the dependent step once all of its dependencies have been removed.
                if remaining_dependencies[dependent_step_id] == 0:
                    ready.append(dependent_step_id) 

        if processed_steps != len(self._steps):    # if Everything was removable --> No cycle.
            raise ValueError("Execution plan contains cyclic dependencies.")

    def _initialize_ready_steps(self) -> None:
        # Add all steps with no incoming dependencies to the ready queue.
        for step_id, dependencies in self._incoming.items():
            if not dependencies:
                self._ready.append(step_id) 


    def get_ready_steps(self) -> list[ExecutionStep]:
        ready_steps: list[ExecutionStep] = []   

        # Remove all currently ready steps from the queue and return them as a batch i.e. together.
        while self._ready:
            step_id = self._ready.popleft()
            ready_steps.append(self._steps[step_id])    

        return ready_steps  

    def mark_completed(self, step_id: str) -> None:
        # Remove the completed step from the incoming dependencies of all dependent steps.
        for dependent_step_id in self._outgoing[step_id]:
            self._incoming[dependent_step_id].remove(step_id)   

            # Add the dependent step to the ready queue once all of its dependencies are resolved.
            if not self._incoming[dependent_step_id]:
                self._ready.append(dependent_step_id)

    def mark_failed(self, step_id: str) -> None:
        raise NotImplementedError("Fail-fast failure handling is not implemented yet.")