"""
Structured logging module for CloudWatch integration.

Provides JSON-formatted logging compatible with AWS CloudWatch Logs.
"""

import logging
import json
import traceback
import uuid
from datetime import datetime
from typing import Any, Dict, Optional


class JsonFormatter(logging.Formatter):
    """Custom JSON formatter for CloudWatch-compatible structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON string."""
        return record.getMessage()


class StructuredLogger:
    """
    Structured logger for CloudWatch integration.
    
    Emits logs in JSON format with consistent structure including:
    - timestamp (ISO 8601 format)
    - event_type (request, response, error, tavily_call)
    - request_id (correlation ID)
    - event-specific data
    """
    
    def __init__(self, name: str = "searchagent"):
        """
        Initialize structured logger.
        
        Args:
            name: Logger name
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers to avoid duplicates
        self.logger.handlers.clear()
        
        # CloudWatch-compatible JSON formatter
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        self.logger.addHandler(handler)
    
    def _log(self, level: int, data: Dict[str, Any]) -> None:
        """
        Internal method to log structured data.
        
        Args:
            level: Logging level
            data: Data to log
        """
        self.logger.log(level, json.dumps(data))
    
    def generate_request_id(self) -> str:
        """
        Generate a unique request ID.
        
        Returns:
            str: Unique request identifier
        """
        return str(uuid.uuid4())
    
    def log_request(
        self,
        request_id: str,
        query: str,
        tool: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log incoming request.
        
        Args:
            request_id: Unique request identifier for correlation
            query: Search query
            tool: Tool being invoked (tavily_search, tavily_extract, etc.)
            metadata: Optional request metadata
        """
        self._log(logging.INFO, {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "request",
            "request_id": request_id,
            "query": query,
            "tool": tool,
            "metadata": metadata or {}
        })
    
    def log_response(
        self,
        request_id: str,
        response_length: int,
        source_count: int,
        latency_ms: float
    ) -> None:
        """
        Log outgoing response.
        
        Args:
            request_id: Unique request identifier for correlation
            response_length: Length of response text
            source_count: Number of sources included
            latency_ms: Request processing latency in milliseconds
        """
        self._log(logging.INFO, {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "response",
            "request_id": request_id,
            "response_length": response_length,
            "source_count": source_count,
            "latency_ms": latency_ms
        })
    
    def log_error(
        self,
        request_id: str,
        error_type: str,
        error_message: str,
        stack_trace: Optional[str] = None
    ) -> None:
        """
        Log error with full stack trace.
        
        Args:
            request_id: Unique request identifier for correlation
            error_type: Type of error that occurred
            error_message: Error message
            stack_trace: Optional stack trace string
        """
        if stack_trace is None:
            stack_trace = traceback.format_exc()
        
        self._log(logging.ERROR, {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "error",
            "request_id": request_id,
            "error": error_message,
            "error_type": error_type,
            "stack_trace": stack_trace
        })
    
    def log_tavily_call(
        self,
        request_id: str,
        tool: str,
        query: str,
        options: Optional[Dict[str, Any]] = None,
        duration_ms: Optional[float] = None,
        response_size: Optional[int] = None,
        success: bool = True,
        error: Optional[str] = None
    ) -> None:
        """
        Log Tavily API call details.
        
        Args:
            request_id: Unique request identifier for correlation
            tool: Tavily tool used (search, extract, crawl, map)
            query: Query or description of the call
            options: Tool-specific options
            duration_ms: API call duration in milliseconds (optional)
            response_size: Size of response in bytes (optional)
            success: Whether the call succeeded
            error: Error message if call failed
        """
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "tavily_call",
            "request_id": request_id,
            "tool": tool,
            "query": query,
            "options": options or {},
            "success": success
        }
        
        if duration_ms is not None:
            log_data["duration_ms"] = duration_ms
        if response_size is not None:
            log_data["response_size"] = response_size
        if error is not None:
            log_data["error"] = error
            
        self._log(logging.INFO, log_data)
    
    def log_tavily_response(
        self,
        request_id: str,
        tool: str,
        result_count: int
    ) -> None:
        """
        Log Tavily API response.
        
        Args:
            request_id: Unique request identifier for correlation
            tool: Tavily tool used
            result_count: Number of results returned
        """
        self._log(logging.INFO, {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "tavily_response",
            "request_id": request_id,
            "tool": tool,
            "result_count": result_count
        })


# Global logger instance
_logger_instance = None


def get_logger(name: str = "searchagent") -> StructuredLogger:
    """
    Get or create the global logger instance.
    
    Args:
        name: Logger name
        
    Returns:
        StructuredLogger: Global logger instance
    """
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = StructuredLogger(name)
    return _logger_instance


# Convenience alias
logger = get_logger()
