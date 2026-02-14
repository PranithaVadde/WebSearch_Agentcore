"""
Data models for SearchAgent requests, responses, and configuration.

Provides structured data classes for type safety and validation.
"""

import os
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field


@dataclass
class SearchRequest:
    """
    A2A search request structure.
    
    Attributes:
        query: Search query text (required)
        tool: Tavily tool name (required)
        options: Tool-specific options (optional)
        request_id: Unique request identifier (auto-generated)
    """
    query: str
    tool: str
    options: Dict[str, Any] = field(default_factory=dict)
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def validate(self) -> None:
        """
        Validate request structure.
        
        Raises:
            ValueError: If validation fails
        """
        if not self.query or not self.query.strip():
            raise ValueError("Query cannot be empty")
        
        valid_tools = ["tavily_search", "tavily_extract", "tavily_crawl", "tavily_map"]
        if self.tool not in valid_tools:
            raise ValueError(f"Invalid tool: {self.tool}. Must be one of {valid_tools}")
        
        if len(self.query) > 5000:
            raise ValueError("Query exceeds maximum length of 5000 characters")


@dataclass
class SourceMetadata:
    """
    Web source metadata.
    
    Attributes:
        url: Source URL (required)
        title: Source title (required)
        snippet: Content snippet (required)
        score: Relevance score (optional)
        published_date: Publication date (optional)
    """
    url: str
    title: str
    snippet: str
    score: float = 0.0
    published_date: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary.
        
        Returns:
            dict: Source metadata as dictionary
        """
        return {
            "url": self.url,
            "title": self.title,
            "snippet": self.snippet,
            "score": self.score,
            "published_date": self.published_date
        }
    
    def validate(self) -> None:
        """
        Validate source metadata.
        
        Raises:
            ValueError: If validation fails
        """
        if not self.url or not self.url.startswith(("http://", "https://")):
            raise ValueError("Invalid URL format")
        
        if not self.title or not self.title.strip():
            raise ValueError("Title cannot be empty")


@dataclass
class SearchResponse:
    """
    A2A search response structure.
    
    Attributes:
        response: Response text (required)
        sources: List of source metadata (required)
        metadata: Response metadata (required)
        request_id: Request identifier for correlation (required)
    """
    response: str
    sources: List[SourceMetadata]
    metadata: Dict[str, Any]
    request_id: str
    
    def to_json_rpc(self) -> Dict[str, Any]:
        """
        Convert to JSON-RPC 2.0 format.
        
        Returns:
            dict: Response in JSON-RPC 2.0 format
        """
        return {
            "jsonrpc": "2.0",
            "result": {
                "response": self.response,
                "sources": [s.to_dict() for s in self.sources],
                "metadata": self.metadata
            },
            "id": self.request_id
        }


@dataclass
class AgentConfiguration:
    """
    SearchAgent configuration settings.
    
    Attributes:
        model_id: Bedrock model identifier
        region_name: AWS region name
        max_tokens: Maximum tokens to generate
        temperature: Sampling temperature
        tavily_api_key: Tavily API key
        agentcore_runtime_url: AgentCore Runtime URL
        a2a_port: A2A server port
        tavily_timeout: Tavily API timeout in seconds
        a2a_timeout: A2A request timeout in seconds
    """
    model_id: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
    region_name: str = "us-east-1"
    max_tokens: int = 4096
    temperature: float = 0.7
    tavily_api_key: str = ""
    agentcore_runtime_url: str = ""
    a2a_port: int = 9000
    tavily_timeout: int = 30
    a2a_timeout: int = 300
    
    @classmethod
    def from_environment(cls) -> "AgentConfiguration":
        """
        Load configuration from environment variables.
        
        Returns:
            AgentConfiguration instance with values from environment
            
        Raises:
            ValueError: If required environment variables are missing
        """
        config = cls(
            model_id=os.getenv("MODEL_ID", cls.model_id),
            region_name=os.getenv("AWS_REGION", cls.region_name),
            max_tokens=int(os.getenv("MAX_TOKENS", str(cls.max_tokens))),
            temperature=float(os.getenv("TEMPERATURE", str(cls.temperature))),
            tavily_api_key=os.getenv("TAVILY_API_KEY", ""),
            agentcore_runtime_url=os.getenv("AGENTCORE_RUNTIME_URL", ""),
            a2a_port=int(os.getenv("A2A_PORT", str(cls.a2a_port))),
            tavily_timeout=int(os.getenv("TAVILY_TIMEOUT", str(cls.tavily_timeout))),
            a2a_timeout=int(os.getenv("A2A_TIMEOUT", str(cls.a2a_timeout)))
        )
        config.validate()
        return config
    
    def validate(self) -> None:
        """
        Validate configuration.
        
        Raises:
            ValueError: If validation fails
        """
        if not self.tavily_api_key:
            raise ValueError("TAVILY_API_KEY environment variable is required")
        
        if not self.agentcore_runtime_url:
            raise ValueError("AGENTCORE_RUNTIME_URL environment variable is required")
        
        if not self.region_name:
            raise ValueError("AWS_REGION environment variable is required")
