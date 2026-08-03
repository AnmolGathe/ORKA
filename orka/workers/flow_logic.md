Worker (worker.py :: worker())
│
├── Load Job
├── Build ExecutionPlan
├── Execute ExecutionPlan
├── Update Job lifecycle
├── Record Metrics
├── Retry
├── Handle Cancellation
└── Persist Artifacts

            │
            ▼

Planner (planner/planner_interface.py :: build_plan())
│
├── Read Job.workflow
├── Construct ExecutionStep objects
└── Construct ExecutionPlan

            │
            ▼

ExecutionPlan (planner/plan.py)
│
├── ExecutionStep (Runtime step model)
├── ExecutionPlan (Runtime workflow model)
└── Runtime contract between Planner and ExecutionEngine

            │
            ▼

Execution Engine (runtime/execution_engine.py :: execute())
│
├── Receive ExecutionPlan
├── Select Scheduler
├── Delegate execution
└── Return execution status

            │
            ▼

Scheduler (scheduler/*.py :: execute())
│
├── Build dependency graph
├── Validate DAG
├── Resolve ready steps
├── Execute parallel batches
└── Notify completed steps

            │
            ▼

Workload (executors/workloads/*.py :: execute())
│
├── Build runtime request
├── Select executor
├── Orchestrate executor
└── Return ExecutionResult

            │
            ▼

Executor (executors/docker_executor.py)
│
├── create_container()
├── wait()
├── collect_result()
├── stop_container()
└── remove_container()

            │
            ▼

Container Runtime
│
├── Docker (Current)
├── Firecracker (Future)
└── Kubernetes (Future)