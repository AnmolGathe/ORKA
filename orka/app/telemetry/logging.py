"""
Centralized logging infrastructure for ORKA.

Purpose:
- Configure application-wide logging
- Provide consistent log formatting
- Inject service metadata into log records
- Expose reusable logger instances

Why this exists:
Without a centralized logging layer, every module would configure
logging independently, leading to inconsistent formats and
operational debugging difficulties.

Used by:
- FastAPI runtime
- Worker runtime
- Queue layer
- Services
- Repositories
- Future observability components
"""

import logging
import sys

from app.core.config import settings

SERVICE_NAME = settings.SERVICE_NAME

class ServiceFormatter(logging.Formatter):
    """
    Custom formatter that injects ORKA service metadata
    into every log record.
    """

    def format(self, record: logging.LogRecord) -> str:
        record.service_name = SERVICE_NAME
        return super().format(record)
def configure_logging(service_name: str)-> None:

    """
    Configure global logging behavior.

    Should be called exactly once during
    application startup.
    """

    global SERVICE_NAME
    SERVICE_NAME = service_name
    
    root_logger = logging.getLogger()

    # Prevent duplicate handlers during reloads.
    if root_logger.handlers:
        return

    root_logger.setLevel(settings.LOG_LEVEL)

    handler = logging.StreamHandler(sys.stdout)

    formatter = ServiceFormatter(
        fmt=(
            "%(asctime)s | "
            "%(levelname)-8s | "
            "%(service_name)s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler.setFormatter(formatter)

    root_logger.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """
    Return a logger for the supplied module.

    Example:
        logger = get_logger(__name__)
    """

    return logging.getLogger(name)