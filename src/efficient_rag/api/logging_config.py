"""
Structured logging configuration for M7.6.
"""

import logging
import sys
import json
import uuid
from datetime import datetime, timezone
from typing import Optional


class JSONFormatter(logging.Formatter):
    """JSON-formatted logging for structured logs."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_obj = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add request ID if present
        if hasattr(record, "request_id"):
            log_obj["request_id"] = record.request_id
        
        # Add exception info if present
        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, "extra_data"):
            log_obj.update(record.extra_data)
        
        return json.dumps(log_obj)


def setup_logging(level: str = "INFO") -> None:
    """Configure structured logging."""
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, level))
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Add JSON formatter to stdout
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)


class RequestIDFilter(logging.Filter):
    """Add request ID to log records."""
    
    def __init__(self):
        super().__init__()
        self.request_id: Optional[str] = None
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Add request ID to record."""
        if self.request_id:
            record.request_id = self.request_id
        return True


# Global request ID filter
request_id_filter = RequestIDFilter()


def get_logger(name: str) -> logging.Logger:
    """Get a logger with request ID filter."""
    logger = logging.getLogger(name)
    if request_id_filter not in logger.filters:
        logger.addFilter(request_id_filter)
    return logger


def generate_request_id() -> str:
    """Generate a unique request ID."""
    return str(uuid.uuid4())


def set_request_id(request_id: str) -> None:
    """Set the current request ID."""
    request_id_filter.request_id = request_id


def reset_request_id() -> None:
    """Reset the request ID."""
    request_id_filter.request_id = None


def log_request(request_id: str, method: str, path: str) -> None:
    """Log incoming request."""
    logger = get_logger(__name__)
    logger.info(f"Request started", extra={"extra_data": {
        "request_id": request_id,
        "method": method,
        "path": path,
        "event": "request_start"
    }})


def log_response(request_id: str, status_code: int, latency_ms: float) -> None:
    """Log outgoing response."""
    logger = get_logger(__name__)
    logger.info(f"Request completed", extra={"extra_data": {
        "request_id": request_id,
        "status_code": status_code,
        "latency_ms": latency_ms,
        "event": "request_end"
    }})
