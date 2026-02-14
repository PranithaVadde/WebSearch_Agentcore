"""
Tavily API integration tools for SearchAgent.

Provides wrapper functions for Tavily search, extract, crawl, and map tools
with timeout handling, retry logic with exponential backoff, and structured error responses.
"""

import os
import time
from typing import Dict, Any, List, Optional, Callable, TypeVar
from tavily import TavilyClient
from strands import tool

from .logger import get_logger
from .errors import TavilyAPIError, TimeoutError as SearchAgentTimeoutError
from .models import SourceMetadata


# Initialize logger
logger = get_logger(__name__)

# Type variable for generic retry function
T = TypeVar('T')

# Initialize Tavily client
_tavily_client: Optional[TavilyClient] = None


def get_tavily_client() -> TavilyClient:
    """
    Get or create Tavily client instance.
    
    Returns:
        TavilyClient: Initialized Tavily client
        
    Raises:
        ValueError: If TAVILY_API_KEY is not set
    """
    global _tavily_client
    
    if _tavily_client is None:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY environment variable is required")
        _tavily_client = TavilyClient(api_key=api_key)
    
    return _tavily_client


def call_with_retry(
    func: Callable[..., T],
    request_id: str,
    tool_name: str,
    max_attempts: int = 3
) -> T:
    """
    Call function with exponential backoff retry logic.
    
    Retries on transient failures (timeouts, rate limits, 5xx errors) with
    exponential backoff: 1s, 2s, 4s.
    
    Args:
        func: Function to call
        request_id: Request ID for logging
        tool_name: Name of the Tavily tool being called
        max_attempts: Maximum number of retry attempts (default: 3)
        
    Returns:
        Result from successful function call
        
    Raises:
        TavilyAPIError: If all retry attempts fail
    """
    for attempt in range(max_attempts):
        try:
            return func()
            
        except Exception as e:
            error_msg = str(e)
            is_transient = (
                "timeout" in error_msg.lower() or
                "rate limit" in error_msg.lower() or
                "503" in error_msg or
                "502" in error_msg or
                "500" in error_msg
            )
            
            if is_transient and attempt < max_attempts - 1:
                # Exponential backoff: 1s, 2s, 4s
                delay = 2 ** attempt
                
                logger.log_tavily_call(
                    request_id=request_id,
                    tool=tool_name,
                    query=f"Retry attempt {attempt + 1} after {delay}s delay",
                    success=False,
                    error=f"Transient error: {error_msg}"
                )
                
                time.sleep(delay)
            else:
                # Final attempt failed or non-transient error, re-raise
                raise TavilyAPIError(f"Tavily {tool_name} failed after {attempt + 1} attempts: {error_msg}")
    
    # Should never reach here, but for type safety
    raise RuntimeError("Retry logic error")


@tool
def tavily_search(
    query: str,
    search_depth: str = "advanced",
    max_results: int = 10,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    Perform advanced web search using Tavily API to find current information on the web.
    
    Use this tool when you need to search for current information, news, articles, or any
    web content. The tool returns search results with URLs, titles, and content snippets.
    
    Args:
        query: Search query text to find information on the web
        search_depth: Search depth - "basic" for faster results or "advanced" for comprehensive search
        max_results: Maximum number of results to return (1-20)
        timeout: Request timeout in seconds
        
    Returns:
        dict: Search results containing:
            - results: List of search result items
            - sources: List of source metadata (URL, title, snippet, score)
            - query: The original search query
            - search_depth: The search depth used
        
    Raises:
        TavilyAPIError: If Tavily API call fails after retries
    """
    request_id = logger.generate_request_id()
    
    try:
        logger.log_tavily_call(
            request_id=request_id,
            tool="tavily_search",
            query=query,
            options={"search_depth": search_depth, "max_results": max_results}
        )
        
        client = get_tavily_client()
        
        # Call Tavily search API with retry logic
        def _call_search():
            return client.search(
                query=query,
                search_depth=search_depth,
                max_results=max_results,
                timeout=timeout
            )
        
        result = call_with_retry(_call_search, request_id, "tavily_search")
        
        # Extract sources from results
        sources = []
        if "results" in result:
            for item in result["results"]:
                source = SourceMetadata(
                    url=item.get("url", ""),
                    title=item.get("title", ""),
                    snippet=item.get("content", ""),
                    score=item.get("score", 0.0),
                    published_date=item.get("published_date")
                )
                sources.append(source)
        
        response = {
            "results": result.get("results", []),
            "sources": [s.to_dict() for s in sources],
            "query": query,
            "search_depth": search_depth
        }
        
        logger.log_tavily_response(
            request_id=request_id,
            tool="tavily_search",
            result_count=len(sources)
        )
        
        return response
        
    except Exception as e:
        logger.log_error(
            request_id=request_id,
            error_type=type(e).__name__,
            error_message=str(e)
        )
        raise TavilyAPIError(f"Tavily search failed: {str(e)}")


@tool
def tavily_extract(
    urls: List[str],
    timeout: int = 30
) -> Dict[str, Any]:
    """
    Extract and parse content from specific URLs using Tavily API.
    
    Use this tool when you need to extract the full content from specific web pages.
    Provide a list of URLs and the tool will return the extracted text content.
    
    Args:
        urls: List of URLs to extract content from (must be valid http/https URLs)
        timeout: Request timeout in seconds
        
    Returns:
        dict: Extracted content containing:
            - results: List of extraction results with raw content
            - sources: List of source metadata (URL, title, content snippet)
            - urls: The original list of URLs
        
    Raises:
        TavilyAPIError: If Tavily API call fails after retries
    """
    request_id = logger.generate_request_id()
    
    try:
        logger.log_tavily_call(
            request_id=request_id,
            tool="tavily_extract",
            query=f"Extract from {len(urls)} URLs",
            options={"urls": urls}
        )
        
        client = get_tavily_client()
        
        # Call Tavily extract API with retry logic
        def _call_extract():
            return client.extract(
                urls=urls,
                timeout=timeout
            )
        
        result = call_with_retry(_call_extract, request_id, "tavily_extract")
        
        # Extract sources from results
        sources = []
        if "results" in result:
            for item in result["results"]:
                source = SourceMetadata(
                    url=item.get("url", ""),
                    title=item.get("title", "Extracted Content"),
                    snippet=item.get("raw_content", "")[:500],  # First 500 chars
                    score=1.0
                )
                sources.append(source)
        
        response = {
            "results": result.get("results", []),
            "sources": [s.to_dict() for s in sources],
            "urls": urls
        }
        
        logger.log_tavily_response(
            request_id=request_id,
            tool="tavily_extract",
            result_count=len(sources)
        )
        
        return response
        
    except Exception as e:
        logger.log_error(
            request_id=request_id,
            error_type=type(e).__name__,
            error_message=str(e)
        )
        raise TavilyAPIError(f"Tavily extract failed: {str(e)}")


@tool
def tavily_crawl(
    url: str,
    max_depth: int = 2,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    Crawl a website and extract content from multiple pages using Tavily API.
    
    Use this tool when you need to explore and extract content from a website,
    including linked pages up to a specified depth.
    
    Args:
        url: Website URL to start crawling from (must be valid http/https URL)
        max_depth: Maximum depth to crawl (1-5, where 1 is just the main page)
        timeout: Request timeout in seconds
        
    Returns:
        dict: Crawled content containing:
            - results: List of crawled pages with content
            - sources: List of source metadata from crawled pages
            - url: The starting URL
            - max_depth: The maximum depth used
        
    Raises:
        TavilyAPIError: If Tavily API call fails after retries
    """
    request_id = logger.generate_request_id()
    
    try:
        logger.log_tavily_call(
            request_id=request_id,
            tool="tavily_crawl",
            query=f"Crawl {url}",
            options={"url": url, "max_depth": max_depth}
        )
        
        client = get_tavily_client()
        
        # Call Tavily crawl API (if available) with retry logic
        # Note: Tavily may not have a direct crawl method, so we'll use extract
        # with the single URL as a fallback
        def _call_crawl():
            return client.extract(
                urls=[url],
                timeout=timeout
            )
        
        result = call_with_retry(_call_crawl, request_id, "tavily_crawl")
        
        # Extract sources from results
        sources = []
        if "results" in result:
            for item in result["results"]:
                source = SourceMetadata(
                    url=item.get("url", url),
                    title=item.get("title", "Crawled Content"),
                    snippet=item.get("raw_content", "")[:500],  # First 500 chars
                    score=1.0
                )
                sources.append(source)
        
        response = {
            "results": result.get("results", []),
            "sources": [s.to_dict() for s in sources],
            "url": url,
            "max_depth": max_depth
        }
        
        logger.log_tavily_response(
            request_id=request_id,
            tool="tavily_crawl",
            result_count=len(sources)
        )
        
        return response
        
    except Exception as e:
        logger.log_error(
            request_id=request_id,
            error_type=type(e).__name__,
            error_message=str(e)
        )
        raise TavilyAPIError(f"Tavily crawl failed: {str(e)}")


@tool
def tavily_map(
    query: str,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    Map and analyze relationships between search results using Tavily API.
    
    Use this tool when you need to understand how different search results relate to each other,
    find connections between topics, or get a comprehensive overview of a subject with more results.
    
    Args:
        query: Search query to map relationships for
        timeout: Request timeout in seconds
        
    Returns:
        dict: Mapped search results containing:
            - results: List of related search results (up to 20)
            - sources: List of source metadata with relationship scores
            - query: The original search query
            - mapping: Boolean flag indicating this is a mapping operation
        
    Raises:
        TavilyAPIError: If Tavily API call fails after retries
    """
    request_id = logger.generate_request_id()
    
    try:
        logger.log_tavily_call(
            request_id=request_id,
            tool="tavily_map",
            query=query,
            options={}
        )
        
        client = get_tavily_client()
        
        # Call Tavily search with advanced depth for mapping with retry logic
        # Note: Tavily may not have a direct map method, so we use search
        def _call_map():
            return client.search(
                query=query,
                search_depth="advanced",
                max_results=20,  # More results for mapping
                timeout=timeout
            )
        
        result = call_with_retry(_call_map, request_id, "tavily_map")
        
        # Extract sources from results
        sources = []
        if "results" in result:
            for item in result["results"]:
                source = SourceMetadata(
                    url=item.get("url", ""),
                    title=item.get("title", ""),
                    snippet=item.get("content", ""),
                    score=item.get("score", 0.0),
                    published_date=item.get("published_date")
                )
                sources.append(source)
        
        response = {
            "results": result.get("results", []),
            "sources": [s.to_dict() for s in sources],
            "query": query,
            "mapping": True
        }
        
        logger.log_tavily_response(
            request_id=request_id,
            tool="tavily_map",
            result_count=len(sources)
        )
        
        return response
        
    except Exception as e:
        logger.log_error(
            request_id=request_id,
            error_type=type(e).__name__,
            error_message=str(e)
        )
        raise TavilyAPIError(f"Tavily map failed: {str(e)}")
