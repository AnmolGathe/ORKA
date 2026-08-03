# ORKA Architecture Layers

## Purpose

This document defines the major architectural layers used throughout ORKA.

Understanding these layers is critical because every new component added to the system should belong to a clearly defined layer with a specific responsibility.

A common mistake in backend systems is mixing responsibilities. When layers are respected, the codebase remains maintainable, scalable, and easier to debug.

---

# What is a Layer?

A layer is a logical boundary within the system.

Each layer has a single responsibility and communicates with neighboring layers through well-defined interfaces.

Instead of one large function handling everything, responsibilities are separated into specialized layers.

---

# What is Persistence?

Persistence means data continues to exist even after the application stops running.

Example:

```python
jobs = []
jobs.append({"id": 1})
```

If the application stops, the data disappears because it only exists in memory.

Now consider PostgreSQL:

```text
jobs
 ├── id
 ├── status
 ├── payload
 └── created_at
```

The data remains available even after FastAPI restarts.

Therefore:

```text
PostgreSQL = Persistence Layer
```

because it provides durable storage.

---

# Complete ORKA Architecture

```text
Client
    ↓
API Layer
    ↓
Service Layer
    ↓
Repository Layer
    ↓
Persistence Layer (PostgreSQL)

    ↓

Queue Layer (Redis)

    ↓

Worker Runtime Layer

    ↓

Execution Layer

    ↓

Observability Layer
```

Each layer exists for a specific reason.

---

# 1. API Layer

## Responsibility

The API Layer handles communication with external clients.

It receives requests, validates incoming data, and returns responses.

## Location

```text
app/api/
```

## Examples

```http
POST /jobs
GET /jobs/{id}
```

## Knows About

```text
HTTP
JSON
Status Codes
Request Validation
Response Serialization
```

## Should NOT Know About

```text
SQL Queries
Redis Operations
Database Transactions
```

## Mental Model

```text
Receptionist
```

The receptionist receives requests and forwards them to the correct department.

---

# 2. Service Layer

## Responsibility

The Service Layer contains business logic.

It decides what should happen when a request is processed.

## Location

```text
app/services/
```

## Examples

```text
Can this job be submitted?
Should the job be rejected?
Should it be queued?
What should its initial status be?
```

## Knows About

```text
Application Rules
Business Logic
Workflow Coordination
```

## Should NOT Know About

```text
HTTP Details
SQL Queries
```

## Mental Model

```text
Manager
```

The manager makes decisions and coordinates work.

---

# 3. Repository Layer

## Responsibility

The Repository Layer handles all database access.

It acts as a bridge between application logic and persistent storage.

## Location

```text
app/repositories/
```

## Examples

```text
create_job()
get_job_by_id()
update_job_status()
```

## Knows About

```text
SQLAlchemy
Queries
Transactions
Database Access
```

## Should NOT Know About

```text
HTTP
Status Codes
Business Rules
```

## Mental Model

```text
Clerk
```

The clerk reads and writes records.

---

# 4. Persistence Layer

## Responsibility

Stores data permanently.

## Technology

```text
PostgreSQL
```

## Stores

```text
Jobs
Executions
Audit Records
Future Metadata
```

## Mental Model

```text
Storage Room
```

The storage room physically holds records.

---

# 5. Queue Layer

## Responsibility

Transfers work between producers and consumers asynchronously.

## Technology

```text
Redis
```

## Why It Exists

Without a queue:

```text
API
 ↓
Worker
```

Both systems become tightly coupled.

With Redis:

```text
API
 ↓
Redis
 ↓
Worker
```

The systems become independent and scalable.

## Mental Model

```text
Dispatch Center
```

Receives work and distributes it to workers.

---

# 6. Worker Runtime Layer

## Responsibility

Consumes jobs from the queue and manages their execution lifecycle.

## Location

```text
workers/runtime/
```

## Examples

```text
Receive Job
Mark Running
Handle Failures
Mark Completed
```

## Mental Model

```text
Supervisor
```

The supervisor manages workers performing tasks.

---

# 7. Execution Layer

## Responsibility

Performs the actual work requested by a job.

## Location

```text
workers/executors/
```

## Examples

```text
Python Executor
Shell Executor
Docker Executor
Future Plugin Executors
```

## Mental Model

```text
Worker
```

The worker performs the assigned task.

---

# 8. Observability Layer

## Responsibility

Provides visibility into system behavior.

## Location

```text
app/telemetry/
workers/telemetry/
```

## Examples

```text
Logging
Metrics
Tracing
Monitoring
```

## Questions It Answers

```text
Why did a job fail?
How many jobs executed today?
How long do jobs take?
Which worker is overloaded?
```

## Mental Model

```text
Security Camera System
```

Records what happened throughout the system.

---

# End-to-End Job Flow

A completed ORKA job submission flow will eventually look like:

```text
Client
   │
   ▼
POST /jobs
   │
   ▼
API Layer
   │
   ▼
Service Layer
   │
   ├── Persist Job
   ▼
Repository Layer
   │
   ▼
PostgreSQL

   │
   └── Enqueue Job
         ▼
       Redis
         ▼
     Worker Runtime
         ▼
      Executor
         ▼
      Result
         ▼
Repository Layer
         ▼
PostgreSQL
```

---

# Quick Recall

```text
API Layer
    ↓
Handles HTTP Communication

Service Layer
    ↓
Contains Business Logic

Repository Layer
    ↓
Handles Database Access

Persistence Layer
    ↓
Stores Data Permanently

Queue Layer
    ↓
Moves Work

Worker Runtime Layer
    ↓
Manages Execution

Execution Layer
    ↓
Performs Work

Observability Layer
    ↓
Explains What Happened
```

---

# Key Principle

```text
A layer should have one primary responsibility.
```

When responsibilities are mixed, systems become difficult to scale, test, and maintain.

When responsibilities are separated, each layer can evolve independently while keeping the overall architecture clean and predictable.
