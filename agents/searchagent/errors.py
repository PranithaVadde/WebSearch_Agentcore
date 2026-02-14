"""
Custom error classes for SearchAgent.

Defines error types with JSON-RPC 2.0 formatting for A2A protocol compliance.
"""

from typing import Dict, Any, Optional


class A2AError(Exception):
    """
    Base class for A2A protocol errors.
    
    Provides methods to convert errors to JSON-RPC 2.0 format.
    """
    
    def __init__(self, code: int, message: str, details: str = "", request_id: Optional[str] = None):
        """
        Initialize A2A error.
        
        Args:
            code: JSON-RPC 2.0 error code
            message: Human-readable error message
            details: Additional error context
            request_id: Request ID for correlation
        """
        self.code = code
        self.message = message
        self.details = details
        self.request_id = request_id
        super().__init__(message)
    
    def to_json_rpc(self, request_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Convert error to JSON-RPC 2.0 format.
        
        Args:
            request_id: Request ID to include in response (overrides instance request_id)
        
        Returns:
            dict: Error in JSON-RPC 2.0 format
        """
        rid = request_id or self.request_id
        return {
            "jsonrpc": "2.0",
            "error": {
                "code": self.code,
                "message": self.message,
                "data": {
                    "request_id": rid,
                    "details": self.details
                }
            },
            "id": rid
        }
    
    def to_http_status(self) -> int:
        """
        Map JSON-RPC error code to HTTP status.
        
        Returns:
            int: HTTP status code
        """
        # JSON-RPC 2.0 error code to HTTP status mapping
        error_status_map = {
            -32700: 400,  # Parse error
            -32600: 400,  # Invalid Request
            -32601: 404,  # Method not found
            -32602: 400,  # Invalid params
            -32603: 500,  # Internal error
        }
        return error_status_map.get(self.code, 500)


class ValidationError(A2AError):
    """Error for invalid client requests (JSON-RPC -32602)."""
    
    def __init__(self, message: str, details: str = "", request_id: Optional[str] = None):
        """
        Initialize validation error.
        
        Args:
            message: Error message
            details: Additional details
            request_id: Request ID for correlation
        """
        super().__init__(-32602, message, details, request_id)


class TimeoutError(A2AError):
    """Error for request timeouts (JSON-RPC -32603)."""
    
    def __init__(self, message: str = "Request processing timed out", details: str = "", request_id: Optional[str] = None):
        """
        Initialize timeout error.
        
        Args:
            message: Error message
            details: Additional details
            request_id: Request ID for correlation
        """
        super().__init__(-32603, message, details, request_id)


class TavilyAPIError(A2AError):
    """Error for Tavily API failures (JSON-RPC -32603)."""
    
    def __init__(self, message: str, details: str = "", request_id: Optional[str] = None):
        """
        Initialize Tavily API error.
        
        Args:
            message: Error message
            details: Additional details
            request_id: Request ID for correlation
        """
        super().__init__(-32603, message, details, request_id)


class BedrockAPIError(A2AError):
    """Error for Bedrock API failures (JSON-RPC -32603)."""
    
    def __init__(self, message: str, details: str = "", request_id: Optional[str] = None):
        """
        Initialize Bedrock API error.
        
        Args:
            message: Error message
            details: Additional details
            request_id: Request ID for correlation
        """
        super().__init__(-32603, message, details, request_id)
