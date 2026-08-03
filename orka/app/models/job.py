from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime
from sqlalchemy import Enum
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.db.base import Base


class JobStatus(str, enum.Enum):
    PENDING = "PENDING"      # Persisted, not queued
    QUEUED = "QUEUED"        # Waiting in Redis
    RUNNING = "RUNNING"      # Being executed by worker
    COMPLETED = "COMPLETED"  # Execution successful
    FAILED = "FAILED"        # Execution failed
    CANCELLED = "CANCELLED"  # Execution Cancelled
    TIMED_OUT = "TIMED_OUT"  # Execution taking longer than allowed time

class JobType(str, enum.Enum):
    HTTP_PROBE = "HTTP_PROBE" # more can be added latter

class Job(Base):
    __tablename__ = "jobs"

    __table_args__ = {}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    name: Mapped[str | None] = mapped_column(
        nullable=True,
    )

    workflow: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus),
        nullable=False,
        default=JobStatus.PENDING,
    )


    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )