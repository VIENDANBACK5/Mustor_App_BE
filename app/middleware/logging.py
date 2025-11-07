"""
Custom logging middleware to filter out noisy endpoints
"""
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class FilterHealthCheckLogs(logging.Filter):
    """Filter to exclude health-check endpoint from access logs"""
    
    def filter(self, record: logging.LogRecord) -> bool:
        # Filter out health-check requests from uvicorn access logs
        message = record.getMessage()
        return "/api/health-check" not in message


def setup_logging_filters():
    """Setup logging filters to reduce noise"""
    # Apply filter to uvicorn access logger
    uvicorn_access = logging.getLogger("uvicorn.access")
    uvicorn_access.addFilter(FilterHealthCheckLogs())
