"""
ORKA application runtime entrypoint.

Purpose:
- Bootstrap FastAPI application
- Initialize global runtime configuration
- Register API routes
- Expose runtime health endpoints

This file acts as the primary control-plane runtime bootstrap.

Future responsibilities:
- middleware registration
- telemetry initialization
- lifecycle hooks
- route mounting
- dependency injection wiring
- exception handlers
"""

from fastapi import FastAPI

from app.api.health import router as health_router
from app.core.config import settings
from app.api.job_routes import router as job_router
from app.api.plan_resolver_routes import router as plan_resolver_router
from app.telemetry.logging import configure_logging, get_logger
from app.api.metrics_routes import metrics_router

#immediately before creating the FastAPI app, configuring the Logger.
configure_logging("orka-api")

logger = get_logger(__name__)
logger.info("Initializing ORKA API runtime")


# Initialize FastAPI runtime instance.
#
# title:
# Human-readable application identifier shown in:
# - OpenAPI docs
# - Swagger UI
# - API metadata
#

app = FastAPI(
    title=settings.APP_NAME
)

app.include_router(health_router)
app.include_router(plan_resolver_router)
app.include_router(job_router)
app.include_router(metrics_router)

@app.get("/")
async def root():
    """
    Root runtime health endpoint.

    Purpose:
    - Verify application bootstrap succeeded
    - Verify FastAPI runtime is operational
    - Basic connectivity check

    Later this will evolve into:
    - deeper health checks
    - dependency validation
    - runtime diagnostics
    """

    return {
        "message": f"{settings.APP_NAME} runtime online"
    }