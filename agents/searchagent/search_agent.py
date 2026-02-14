"""
SearchAgent main entry point for AWS Bedrock AgentCore Runtime.

This module implements the SearchAgent as a specialist agent that provides
web search capabilities using Tavily tools and AWS Bedrock Claude models.
"""

import os
import traceback
from typing import Dict, Any
from datetime import datetime, timezone
from strands import Agent
from strands.models import BedrockModel
from bedrock_agentcore import BedrockAgentCoreApp

from .logger import get_logger
from .models import AgentConfiguration
from .errors import ValidationError, TavilyAPIError, BedrockAPIError
from .tavily_tools import (
    tavily_search,
    tavily_extract,
    tavily_crawl,
    tavily_map
)

# Initialize logger
logger = get_logger(__name__)

# Load configuration from environment
config = AgentConfiguration.from_environment()

# Initialize BedrockAgentCoreApp
app = BedrockAgentCoreApp()

# Configure Bedrock model
bedrock_model = BedrockModel(
    model_id=config.model_id,
    region_name=config.region_name,
    temperature=config.temperature,
    max_tokens=config.max_tokens
)

# Initialize Strands Agent with Bedrock model and Tavily tools
agent = Agent(
    model=bedrock_model,
    tools=[tavily_search, tavily_extract, tavily_crawl, tavily_map],
    system_prompt="""You are a web search specialist agent with access to Tavily search tools.

Your capabilities:
- tavily_search: Search the web for current information with advanced depth
- tavily_extract: Extract content from specific URLs
- tavily_crawl: Crawl websites and extract content from multiple pages
- tavily_map: Map relationships between search results

When responding:
1. Use the appropriate tool based on the user's request
2. Provide comprehensive, accurate information from search results
3. Always include source URLs and titles in your response
4. Synthesize information from multiple sources when relevant
"""
)


@app.entrypoint
def invoke(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main entrypoint for SearchAgent invocations.
    
    This function is called by AgentCore Runtime when the agent is invoked.
    
    Args:
        payload: Request payload containing:
            - prompt: User query/message (required)
            - session_id: Optional session identifier
            
    Returns:
        dict: Response containing:
            - result: Agent's response message
            - sources: List of source metadata from search results
            - timestamp: Response timestamp
    """
    request_id = logger.generate_request_id()
    
    try:
        # Extract user message from payload
        user_message = payload.get("prompt", "")
        if not user_message:
            raise ValidationError("No prompt found in payload. Please provide a 'prompt' key.")
        
        logger.log_request(
            request_id=request_id,
            query=user_message,
            tool="invoke",
            metadata={"payload_keys": list(payload.keys())}
        )
        
        # Invoke the agent
        result = agent(user_message)
        
        # Extract sources from tool results in conversation history
        sources = []
        for message in agent.messages:
            if message.get("role") == "user":
                for content in message.get("content", []):
                    if "toolResult" in content:
                        tool_result = content["toolResult"]
                        # Check if tool result contains sources
                        for result_content in tool_result.get("content", []):
                            if isinstance(result_content, dict) and "sources" in result_content:
                                sources.extend(result_content["sources"])
        
        response = {
            "result": result.message,
            "sources": sources,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "model": config.model_id
        }
        
        logger.log_response(
            request_id=request_id,
            response_length=len(result.message),
            source_count=len(sources),
            latency_ms=0  # Could calculate actual latency if needed
        )
        
        return response
        
    except ValidationError as e:
        logger.log_error(
            request_id=request_id,
            error_type="ValidationError",
            error_message=str(e)
        )
        raise
        
    except TavilyAPIError as e:
        logger.log_error(
            request_id=request_id,
            error_type="TavilyAPIError",
            error_message=str(e)
        )
        raise
        
    except Exception as e:
        logger.log_error(
            request_id=request_id,
            error_type=type(e).__name__,
            error_message=str(e),
            stack_trace=traceback.format_exc()
        )
        raise


if __name__ == "__main__":
    # Run the app locally for testing
    app.run()
