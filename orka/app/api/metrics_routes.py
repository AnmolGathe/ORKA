from fastapi import APIRouter
from fastapi.responses import Response

from prometheus_client import CONTENT_TYPE_LATEST, generate_latest


metrics_router = APIRouter(
    tags=["Metrics"],
)


@metrics_router.get("/metrics")
async def get_metrics() -> Response:
    """Expose Prometheus metrics."""

    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )