import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from api.core.config import settings


def setup_logging() -> None:
    log_directory = Path(__file__).resolve().parents[3] / settings.LOG_DIR
    log_directory.mkdir(parents=True, exist_ok=True)

    log_file = log_directory / "buildflow.log"

    log_format = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

    formatter = logging.Formatter(log_format)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=settings.LOG_FILE_MAX_BYTES,
        backupCount=settings.LOG_FILE_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(settings.LOG_LEVEL.upper())
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)

    if not any(getattr(h, "_buildflow_handler", False) for h in root_logger.handlers):
        console_handler._buildflow_handler = True
        file_handler._buildflow_handler = True

        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)
