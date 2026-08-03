from app.models.job import JobType

from workers.executors.workloads.workload import Workload


class ExecutionRegistry:
    """
    Central registry that maps a JobType to its corresponding Workload.

    Purpose
    -------
    The Worker should not know how to execute every JobType.

    Instead, it asks the registry:

        "Give me the Workload responsible for this JobType."

    This allows new workload types to be added without modifying
    the Worker implementation.
    """

    def __init__(self):
        # Stores the mapping:
        #
        # JobType.HTTP_PROBE  -> HTTPProbeWorkload
        #
        # Notice that we store the Workload CLASS,
        # not an instantiated object.
        self._registry: dict[JobType, type[Workload]] = {}

    def register(self, job_type: JobType, workload: type[Workload]) -> None:
        """
        Register a Workload for a specific JobType.

        Raises:
            ValueError:
                If a Workload has already been registered
                for the given JobType.
        """

        # Prevent accidental duplicate registrations.
        if job_type in self._registry:
            raise ValueError(f"{job_type} is already registered.")

        self._registry[job_type] = workload

    def unregister(self, job_type: JobType) -> None:
        """
        Remove a registered Workload.

        Used mainly for testing or future plugin unloading.
        """

        # pop(..., None) avoids raising KeyError
        # if the JobType was never registered.
        self._registry.pop(job_type, None)

    def get(self, job_type: JobType) -> type[Workload]:
        """
        Retrieve the Workload class responsible
        for the given JobType.

        Raises:
            ValueError:
                If ORKA does not support the requested JobType.
        """

        try:
            return self._registry[job_type]

        except KeyError:
            raise ValueError(f"Unsupported job type: {job_type}")

    def supported_types(self) -> list[JobType]:
        """
        Return all JobTypes currently supported by ORKA.

        Useful for diagnostics, testing and future APIs.
        """

        return list(self._registry.keys())


# Global singleton registry.
#
# The entire Worker Runtime shares a single registry instance.
#
# During startup, every supported Workload registers itself here.
registry = ExecutionRegistry()