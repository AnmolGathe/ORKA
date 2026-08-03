# ORKA — Phase 1A Documentation

## Runtime Infrastructure Foundation

---

# Document Information

| Field   | Value                             |
| ------- | --------------------------------- |
| Project | ORKA                              |
| Phase   | Phase 1A                          |
| Status  | Completed                         |
| Focus   | Runtime Infrastructure Foundation |
| Date    | May 2026                          |

---

# Phase Objective

The goal of Phase 1A was **not** to build APIs or business logic.

The goal was to establish the foundational runtime infrastructure upon which the entire ORKA execution platform will be built.

At the end of this phase we wanted to prove:

```text
FastAPI
    ↓
Configuration
    ↓
SQLAlchemy Engine
    ↓
Session Lifecycle
    ↓
PostgreSQL
```

works correctly.

---

# What Was Built

## Infrastructure Layer

### Docker Compose

Provisioned:

```text
PostgreSQL 16
Redis 7
```

using Docker containers.

Purpose:

```text
Provide local development infrastructure
without requiring host installations.
```

---

### docker-compose.yml

```yaml
services:
  postgres:
    image: postgres:16

  redis:
    image: redis:7
```

---

# PostgreSQL Persistence Strategy

Chosen Approach:

```text
Named Docker Volume
```

Configuration:

```yaml
volumes:
  - postgres_data:/var/lib/postgresql/data
```

---

## Why Not Bind Mount?

Example:

```yaml
- ./postgres_data:/var/lib/postgresql/data
```

would create a bind mount.

Rejected because:

* WSL permission issues
* filesystem inconsistencies
* DB ownership conflicts
* infrastructure state mixed with source code

---

## Why Named Volume?

Benefits:

* Docker-managed persistence
* clean infrastructure separation
* easier resets
* safer PostgreSQL storage semantics

Mental Model:

```text
Container = Compute

Volume = Storage
```

---

# Project Structure

Created:

```text
orka/
├── app/
├── workers/
├── docs/
├── tests/
├── docker/
├── scripts/
├── .env
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

---

# Architecture Reasoning

---

## app/

Control Plane

Contains:

```text
API
Lifecycle
Repositories
Services
Configuration
Database Layer
```

Responsible for:

```text
Accepting requests
Managing execution state
Coordinating infrastructure
```

---

## workers/

Data Plane

Contains:

```text
Execution Runtime
Executors
Worker Processes
Telemetry
```

Responsible for:

```text
Performing actual work
```

---

# Current app Structure

```text
app/
├── api/
├── core/
│   └── config.py
├── db/
│   ├── base.py
│   ├── models.py
│   └── session.py
├── lifecycle/
├── main.py
├── models/
├── queue/
├── repositories/
├── schemas/
├── services/
└── telemetry/
```

---

# Configuration Layer

File:

```text
app/core/config.py
```

---

## Purpose

Provide centralized configuration management.

Instead of:

```python
os.getenv(...)
```

scattered throughout the codebase.

---

## Why?

Large systems become difficult to maintain when configuration access is decentralized.

Configuration should have:

* type validation
* startup validation
* centralized ownership

---

## Implemented Using

```python
BaseSettings
```

from:

```python
pydantic-settings
```

---

## Example

```python
class Settings(BaseSettings):
    POSTGRES_HOST: str
    POSTGRES_PORT: int
```

---

## Benefits

### Type Safety

Bad:

```env
POSTGRES_PORT=abc
```

Application fails immediately.

Good.

Fail-fast behavior is desirable.

---

# FastAPI Runtime Bootstrap

File:

```text
app/main.py
```

---

## Purpose

Application entrypoint.

Responsible for:

* FastAPI initialization
* configuration loading
* route registration
* runtime startup

---

## Mental Model

```text
Process
   ↓
FastAPI Runtime
   ↓
Application Routes
```

---

# Root Endpoint

Implemented:

```http
GET /
```

Response:

```json
{
  "message": "ORKA runtime online"
}
```

Purpose:

```text
Verify application bootstrap success.
```

---

# Database Infrastructure Layer

Directory:

```text
app/db/
```

---

# base.py

File:

```text
app/db/base.py
```

---

## Purpose

Provide central ORM registry.

Implemented:

```python
class Base(DeclarativeBase):
    pass
```

---

## What is Base?

Parent class for all future ORM models.

Example:

```python
class Job(Base):
    ...
```

---

## What is Metadata?

Quick Recall:

```text
Metadata = SQLAlchemy's master record
of all database tables.
```

Contains:

* tables
* columns
* relationships
* constraints

---

## Mental Model

```text
Base.metadata
       ↓
     Job
     User
     Log
```

---

## Used By

* SQLAlchemy
* Alembic

---

## What is Alembic?

Quick Recall:

```text
Database migration tool.
```

Purpose:

```text
Keep database schema synchronized
with application models.
```

---

# session.py

File:

```text
app/db/session.py
```

Most important infrastructure file in Phase 1A.

---

# DATABASE_URL

Purpose:

```text
Connection string describing how
SQLAlchemy reaches PostgreSQL.
```

Example:

```text
postgresql+asyncpg://orka:orka@localhost:5432/orka
```

---

## Breakdown

```text
postgresql
      ↓
Database Type

asyncpg
      ↓
Async Driver

orka:orka
      ↓
Credentials

localhost:5432
      ↓
Server Location

orka
      ↓
Database Name
```

---

# Engine

Created using:

```python
create_async_engine(...)
```

---

## What is Engine?

Quick Recall:

```text
Engine = Database Infrastructure Manager
```

---

## Responsibilities

* connection creation
* connection pooling
* database communication

---

## What Engine Is NOT

```text
Engine ≠ Connection
```

---

## Mental Model

```text
Engine
    ↓
Connection Pool
    ↓
PostgreSQL
```

---

# Connection Pooling

Purpose:

Avoid creating a new connection for every request.

Without Pool:

```text
Request
    ↓
Create Connection
    ↓
Query
    ↓
Destroy Connection
```

Expensive.

---

With Pool:

```text
Request
    ↓
Borrow Connection
    ↓
Query
    ↓
Return Connection
```

Efficient.

---

# pool_pre_ping

Purpose:

Verify pooled connection is still alive before reuse.

Mental Model:

```text
Borrow Connection
       ↓
Are You Alive?
       ↓
Yes → Use
No  → Replace
```

Prevents:

* stale connection failures
* broken pipe errors
* closed connection errors

---

# SessionLocal

Created using:

```python
async_sessionmaker(...)
```

---

## What is SessionLocal?

Quick Recall:

```text
Session Factory
```

Creates Sessions.

Does NOT create them immediately.

---

## Mental Model

```text
Engine
   ↓
Session Factory
   ↓
Session A

Session B

Session C
```

---

# Session

Quick Recall:

```text
Session = Unit of Work
```

Represents:

* transaction scope
* ORM state tracking
* commit boundary

---

Example:

```text
Create Job
Update Status
Insert Log
Commit
```

One Session.

---

## Important

```text
Session ≠ Connection
```

Session borrows connections from Engine.

---

# get_db()

Purpose:

Provide FastAPI-managed Session lifecycle.

---

## Mental Model

```text
Request Starts
      ↓
Create Session
      ↓
Use Session
      ↓
Request Ends
      ↓
Close Session
```

Benefits:

* automatic cleanup
* no connection leaks
* consistent lifecycle management

---

# Async Concepts Learned

---

# await

Quick Recall:

```text
Pause current task
without blocking other tasks.
```

Mental Model:

```text
Request A waiting for DB
          ↓
Request B continues running
```

---

# Async Session

Purpose:

Allow database operations without blocking the event loop.

Benefits:

* better concurrency
* better scalability

---

# Database Connectivity Verification

Implemented:

```http
GET /health/db
```

---

## Purpose

Verify:

```text
Session
Engine
Pool
PostgreSQL
```

all work together.

---

# Query Used

```sql
SELECT 1;
```

---

## Why SELECT 1?

Smallest possible health check query.

Purpose:

```text
Can PostgreSQL execute a query?
```

NOT:

```text
Does business logic work?
```

---

# scalar()

Quick Recall:

```text
Return first value from first row.
```

Example:

```sql
SELECT 1;
```

returns:

```python
1
```

---

# Successful Validation

Received:

```json
{
  "database": "healthy",
  "result": 1
}
```

---

# What This Proved

Successfully validated:

```text
HTTP Request
      ↓
FastAPI
      ↓
Session
      ↓
Engine
      ↓
Connection Pool
      ↓
PostgreSQL
      ↓
SQL Execution
      ↓
Response
```

---

# Key Concepts Learned

---

## ORM

Object Relational Mapping

Maps:

```text
Python Objects
       ↓
Database Tables
```

---

## SQLAlchemy

Python Database Toolkit + ORM.

Responsibilities:

* connectivity
* pooling
* transactions
* object mapping

---

## Engine

Database infrastructure manager.

---

## Session

Unit of work.

---

## Connection Pool

Reusable database connections.

---

## Async Session

Non-blocking database operations.

---

## N+1 Problem

ORM performance issue.

Example:

```text
1 Query
  +
100 Additional Queries
```

Result:

```text
101 Queries
```

Bad for performance.

---

# Final Architecture After Phase 1A

```text
Client
   ↓
FastAPI
   ↓
Routes
   ↓
Session
   ↓
Engine
   ↓
Connection Pool
   ↓
PostgreSQL
```

---

# Phase 1A Completion Status

Completed:

```text
✓ Project Structure
✓ Docker Infrastructure
✓ PostgreSQL Container
✓ Redis Container
✓ Configuration System
✓ FastAPI Runtime Bootstrap
✓ SQLAlchemy Engine
✓ Session Lifecycle
✓ Database Connectivity Verification
```

Remaining for Phase 1:

```text
□ ORM Foundation
□ Alembic Migrations
□ Job Model
□ Job Submission API
□ Redis Queue Integration
□ Worker Runtime
□ Execution Lifecycle
□ Structured Logging
□ Observability
```

---

# Outcome

At the end of Phase 1A, ORKA has a fully functioning runtime foundation with verified PostgreSQL connectivity and a production-style database infrastructure layer.

The system is now ready to begin building execution persistence, job lifecycle management, and distributed worker infrastructure in Phase 1B.
