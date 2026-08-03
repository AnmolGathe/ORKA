from app.models.job import JobType

from workers.executors.registry import registry
from workers.executors.workloads.http_probe import HTTPProbeWorkload


def bootstrap_workloads() -> None:
    """
    Register all Workloads supported by ORKA.

    Called once during Worker startup.
    """

    registry.register(JobType.HTTP_PROBE, HTTPProbeWorkload)