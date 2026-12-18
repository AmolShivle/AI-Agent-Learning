import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path


# Create logs directory
LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "day20_observability.jsonl"


class JSONFormatter(logging.Formatter):

    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "event": record.getMessage(),
        }

        if hasattr(record, "details"):
            log_entry["details"] = record.details

        if record.exc_info:
            log_entry["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_entry, default=str)


# Configure logger
logger = logging.getLogger("day20_observability")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    file_handler.setFormatter(JSONFormatter())
    logger.addHandler(file_handler)


def log_event(event: str, details: dict = None):
    logger.info(
        event,
        extra={"details": details or {}}
    )


def log_error(event: str, error: Exception):
    logger.error(
        event,
        extra={
            "details": {
                "error_type": type(error).__name__,
                "error_message": str(error)
            }
        },
        exc_info=True
    )


def start_timer():
    return time.perf_counter()


def get_elapsed_time(start_time: float) -> float:
    return round(time.perf_counter() - start_time, 3)


def log_workflow_start(user_query: str):
    log_event(
        "workflow_started",
        {"user_query": user_query}
    )


def log_workflow_complete(
    status: str,
    duration: float
):
    log_event(
        "workflow_completed",
        {
            "status": status,
            "duration_seconds": duration
        }
    )


def log_agent_start(agent_name: str):
    log_event(
        "agent_started",
        {"agent_name": agent_name}
    )


def log_agent_complete(
    agent_name: str,
    duration: float,
    status: str = "COMPLETED"
):
    log_event(
        "agent_completed",
        {
            "agent_name": agent_name,
            "status": status,
            "duration_seconds": duration
        }
    )
