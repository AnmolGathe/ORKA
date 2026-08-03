""" metrics.py: ONLY one responsibilty -> Expose application metrics."""
# The worker and API update those metrics.

from prometheus_client import Counter, Gauge, Histogram


jobs_completed_total = Counter(
    "orka_jobs_completed_total",
    "Total number of successfully completed jobs.",
)

jobs_timed_out_total = Counter(
    "jobs_timed_out_total",
    "Total number of timed out jobs.",
)

jobs_failed_total = Counter(
    "orka_jobs_failed_total",
    "Total number of failed jobs.",
)


# -----------------------------
# Job Gauges
# -----------------------------

jobs_running = Gauge(
    "orka_jobs_running",
    "Current number of running jobs.",
)


# -----------------------------
# Job Histograms
# -----------------------------

job_execution_duration_seconds = Histogram(
    "orka_job_execution_duration_seconds",
    "Time spent executing jobs.",
)