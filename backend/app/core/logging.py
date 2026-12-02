
"""
JobConnect - Centralized Logging Configuration

Purpose:
    Configure application-wide logging.

Responsibilities:
    1. Configure the application log level.
    2. Standardize log message formatting.
    3. Send application logs to the console.
    4. Prevent duplicate logging handlers.
    5. Keep application logging separate from Uvicorn logging.
"""

import logging
import sys

from app.core.config import settings


def configure_logging() -> None:
    """
    Configure the JobConnect application logger.

    Development:
        DEBUG level when debug mode is enabled.

    Other environments:
        INFO level.

    Logs are written to standard output.
    """

    # -----------------------------------------------------
    # 1. Determine the logging level
    # -----------------------------------------------------

    log_level = (
        logging.DEBUG
        if settings.app_env == "development" and settings.debug
        else logging.INFO
    )

    # -----------------------------------------------------
    # 2. Get the application logger
    # -----------------------------------------------------

    app_logger = logging.getLogger("app")

    app_logger.setLevel(log_level)

    # Prevent application logs from propagating to the root
    # logger and being printed twice.
    app_logger.propagate = False

    # -----------------------------------------------------
    # 3. Prevent duplicate handlers
    # -----------------------------------------------------

    if not getattr(app_logger, "_jobconnect_configured", False):

        # Create a console handler.
        console_handler = logging.StreamHandler(sys.stdout)

        console_handler.setLevel(log_level)

        # -------------------------------------------------
        # 4. Configure log message formatting
        # -------------------------------------------------

        formatter = logging.Formatter(
            fmt=(
                "%(asctime)s | "
                "%(levelname)s | "
                "%(name)s | "
                "%(message)s"
            ),
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        console_handler.setFormatter(formatter)

        # Attach the handler to the application logger.
        app_logger.addHandler(console_handler)

        # Mark the logger as configured.
        app_logger._jobconnect_configured = True

    # Update handler levels if configuration changes.
    for handler in app_logger.handlers:
        handler.setLevel(log_level)
