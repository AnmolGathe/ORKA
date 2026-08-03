"""
ORM Model Registry

Purpose:

Import all ORM models so that SQLAlchemy registers
them into Base.metadata.

Why?

Alembic discovers database tables through Base.metadata.

If a model is never imported:

    class Job(Base):
        ...

then SQLAlchemy never registers it.

Result:

    Base.metadata does not know the table exists.

and Alembic cannot generate migrations.

Mental Model:

    models.py
          ↓
      imports Job
          ↓
      Job registered
          ↓
    Base.metadata
          ↓
      Alembic
"""

from app.models.job import Job

__all__ = ["Job"]