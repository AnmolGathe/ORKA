""" metrics.py: ONLY one responsibilty -> Expose application metrics."""
# The worker and API update those metrics.

from prometheus_client import Counter, Gauge, Histogram


# -----------------------------
# Job Counters
# -----------------------------

jobs_submitted_total = Counter(
    "orka_jobs_submitted_total",
    "Total number of submitted jobs.",
)