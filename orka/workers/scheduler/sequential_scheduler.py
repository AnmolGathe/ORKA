from workers.scheduler.scheduler_interface import Scheduler
from workers.planner.plan import ExecutionPlan, ExecutionStep

class SequentialScheduler(Scheduler):
    def __init__(self, plan: ExecutionPlan):
        super().__init__(plan) # This calls the parent class's (i.e. Scheduler) constructor.
        self.current_index = 0

    def has_ready_steps(self) -> bool:
        return self.current_index < len(self.plan.steps)
    
    def get_ready_steps(self) -> list[ExecutionStep]:
        if not self.has_ready_steps():
            return []
        return [self.plan.steps[self.current_index]]
    
    def mark_completed(self,step:ExecutionStep) -> None:
        self.current_index += 1

    def mark_failed(self,step:ExecutionStep) -> None:
        self.current_index += 1