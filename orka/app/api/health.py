"""
Health and infrastructure diagnostics endpoints.

Purpose:
- Verify runtime health
- Verify database connectivity
- Verify infrastructure dependencies

Used by:
- Developers
- Monitoring systems
- Future orchestration components
"""

from fastapi import APIRouter
from sqlalchemy import text

from app.db.session import SessionLocal

router = APIRouter(
    prefix="/health",
    tags=["health"],
)


@router.get("/")
async def health_check():
    """
    Basic runtime health check.
    """

    return {
        "status": "healthy"
    }


@router.get("/db")
async def database_health_check():
    """
    Database connectivity verification.

    Purpose:
    - Force a real PostgreSQL connection
    - Verify engine + session configuration
    - Verify PostgreSQL availability
    """

    async with SessionLocal() as session:

        result = await session.execute(
            text("SELECT 1")  # just a minimal sql query which will tell DB to return 1. Coz, we just want to check DB connected or not.
        )

        return {
            "database": "healthy",
            "result": result.scalar()
        }