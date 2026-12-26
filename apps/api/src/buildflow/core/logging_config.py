import json
import logging
from datetime import UTC, datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path

from buildflow.core.config import settings
from buildflow.core.request_context import request_id_context


class RequestIDFilter(logging.Filter):
    """Attach the current request ID to every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_context.get()
        return True


class JSONFormatter(logging.Formatter):
    """Format log records as structured JSON."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=UTC,
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", None),
        }

        for field in (
            "method",
            "path",
            "status_code",
            "duration_ms",
        ):
            value = getattr(record, field, None)
            if value is not None:
                log_data[field] = value

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, default=str)


def setup_logging() -> None:
    log_directory = Path(__file__).resolve().parents[3] / settings.LOG_DIR
    log_directory.mkdir(parents=True, exist_ok=True)

    log_file = log_directory / "buildflow.log"
    formatter = JSONFormatter()

    root_logger = logging.getLogger()
    root_logger.setLevel(settings.LOG_LEVEL.upper())

    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)

    if any(handler.name == "buildflow_console" for handler in root_logger.handlers):
        return

    request_id_filter = RequestIDFilter()

    console_handler = logging.StreamHandler()
    console_handler.name = "buildflow_console"
    console_handler.setFormatter(formatter)
    console_handler.addFilter(request_id_filter)

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=settings.LOG_FILE_MAX_BYTES,
        backupCount=settings.LOG_FILE_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.name = "buildflow_file"
    file_handler.setFormatter(formatter)
    file_handler.addFilter(request_id_filter)

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
