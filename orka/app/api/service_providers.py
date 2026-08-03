"""
Service Providers

What is this?
-------------
This module provides application objects to FastAPI routes.

Purpose:
    Wire application layers together.

Why does it exist?
------------------
Without providers, every route would need to manually create:

    JobRepository(session)
    JobService(repository)

This would duplicate object construction logic across routes.

Providers centralize object creation and dependency wiring.

Who uses it?
------------
FastAPI Routes

Example:
    service: JobService = Depends(get_job_service)

Mental Model
------------
FastAPI
    ↓
Service Provider
    ↓
Repository
    ↓
Service
    ↓
Route

Quick Recall
------------
services/              -> Contains business logic
service_providers.py   -> Creates and supplies service objects

A provider does not implement business logic.
It only constructs and supplies dependencies.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.job_repos import JobRepository
from app.services.job_service import JobService


def get_job_repository(
    session: AsyncSession = Depends(get_db),
) -> JobRepository:
    """
    Create a JobRepository for the current request.

    Request Flow:
        FastAPI
            ↓
        get_db()
            ↓
        AsyncSession
            ↓
        JobRepository(session)

    Note:
        The repository receives the session via dependency injection.
        It does not create its own session.
    """

    return JobRepository(session)


def get_job_service(
    repository: JobRepository = Depends(get_job_repository),
) -> JobService:
    """
    Create a JobService for the current request.

    Request Flow:
        FastAPI
            ↓
        JobRepository
            ↓
        JobService

    Note:
        The service receives the repository via dependency injection.
        It does not create its own repository.
    """

    return JobService(repository)