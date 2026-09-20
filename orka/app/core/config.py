"""
Centralized application configuration layer for ORKA runtime.

Purpose:
- Load infrastructure/runtime configuration from environment variables
- Provide strongly typed application settings
- (Graceful Shutdown) i.e. Fail fast if critical configuration is missing or invalid
- Create a single source of truth for runtime configuration

Why this exists:
Distributed systems quickly become unmanageable when configuration access
is scattered across the codebase using raw os.getenv() calls.

This layer provides:
- type validation
- centralized config management
- predictable runtime initialization
- environment-based deployment flexibility

Used by:
- FastAPI runtime
- PostgreSQL engine
- Redis queue layer
- worker runtime
- telemetry/logging
- future orchestration components
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Main runtime configuration model.

    BaseSettings:
    - Automatically reads values from environment variables
    - Validates types during application startup
    - Raises startup errors if required config is missing

    This acts as the global runtime configuration contract.
    """

    # Application metadata
    APP_NAME: str = "ORKA"

    # AI planning configuration
    ORKA_AI_MODEL: str
    ORKA_AI_API_KEY: str

    # PostgreSQL connection configuration
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str

    # Redis connection configuration
    REDIS_HOST: str
    REDIS_PORT: int

    # Logging configuration
    SERVICE_NAME: str = "orka-api"
    LOG_LEVEL: str = "INFO"

    # Metrics server Port
    WORKER_METRICS_PORT: int = 8001

    # Pydantic settings behavior configuration
    model_config = SettingsConfigDict(
        # Load environment variables from local .env file
        env_file=".env",

        # Enforce exact environment variable names
        # Example:
        # POSTGRES_HOST works
        # postgres_host does NOT work
        case_sensitive=True,
    )


# Global singleton settings object.
#
# This is instantiated once during application startup and reused
# throughout the application lifecycle.
#
# Usage:
# from app.core.config import settings
#
# Example:
# settings.POSTGRES_HOST

settings = Settings()