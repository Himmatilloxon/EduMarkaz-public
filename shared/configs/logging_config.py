import os
import logging
import sys
from pythonjsonlogger import json

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

def setup_logging():
    logger = logging.getLogger()
    logger.setLevel(LOG_LEVEL)

    # Remove default handlers (especially for uvicorn)
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    formatter = json.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s %(pathname)s:%(lineno)d"
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Optional: file logging
    if os.getenv("LOG_TO_FILE", "false").lower() == "true":
        file_handler = logging.FileHandler("logs/server.log")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    uvicorn_logger = logging.getLogger("uvicorn")
    uvicorn_logger.handlers = logger.handlers
    uvicorn_logger.setLevel(LOG_LEVEL)

    uvicorn_access_logger = logging.getLogger("uvicorn.access")
    uvicorn_access_logger.handlers = logger.handlers
    uvicorn_access_logger.setLevel(LOG_LEVEL)

    gunicorn_error_logger = logging.getLogger("gunicorn.error")
    gunicorn_error_logger.handlers = logger.handlers
    gunicorn_error_logger.setLevel(LOG_LEVEL)

    # Quiet down SQLAlchemy noise (stop SQL/params/pool chatter)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.orm").setLevel(logging.WARNING)

    logging.getLogger().info("Logging is configured now")


