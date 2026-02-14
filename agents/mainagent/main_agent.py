"""
Mainagent for SimpleChatbot using Strands Agents and AWS Bedrock AgentCore Runtime.

This module implements the main agent application that processes chat requests
through AWS Bedrock Claude models via the AgentCore Runtime.
"""

import uuid
import time
from strands import Agent
from strands.models import BedrockModel
from bedrock_agentcore import BedrockAgentCoreApp
from .logger import logger
from .errors import (
    AgentError,
    ValidationError,
    TimeoutError,
    RateLimitError,
    BedrockAPIError
)
from .models import AgentRequest, AgentResponse, AgentConfiguration

# Initialize BedrockAgentCoreApp
app = BedrockAgentCoreApp()

# Load configuration from environment
config = AgentConfiguration.from_environment()

# Configure Bedrock model
bedrock_model = BedrockModel(
    model_id=config.model_id,
    region_name=config.region_name,
    temperature=config.temperature,
    max_tokens=config.max_tokens
)

# Create custom tool to invoke SearchAgent via AgentCore Runtime
def search_web(query: str) -> dict:
    """
    Search the web for current information using SearchAgent.
    
    This tool invokes the SearchAgent specialist via AWS Bedrock AgentCore Runtime
    to perform web searches using Tavily API.
    
    Args:
        query: The search query or question to find information about
        
    Returns:
        dict: Search results containing:
            - result: Synthesized answer from search results
            - sources: List of source URLs and titles
            - timestamp: When the search was performed
    """
    import boto3
    import json
    
    searchagent_arn = config.searchagent_arn
    if not searchagent_arn:
        logger.warning("SearchAgent ARN not configured - web search unavailable")
        return {
            "error": "Web search is not configured. Please set SEARCHAGENT_ARN environment variable."
        }
    
    try:
        # Create AgentCore client
        client = boto3.client('bedrock-agentcore', region_name=config.region_name)
        
        # Generate session ID (must be 33+ characters)
        session_id = f"search-session-{uuid.uuid4().hex}"
        
        # Invoke SearchAgent
        response = client.invoke_agent_runtime(
            agentRuntimeArn=searchagent_arn,
            runtimeSessionId=session_id,
            payload=json.dumps({"prompt": query}).encode('utf-8')
        )
        
        # Read response
        response_body = response['response'].read()
        result = json.loads(response_body)
        
        logger.info(f"SearchAgent invoked successfully for query: {query[:50]}...")
        return result
        
    except Exception as e:
        logger.error(f"Failed to invoke SearchAgent: {str(e)}")
        return {
            "error": f"Search failed: {str(e)}"
        }

# Initialize Strands Agent with Bedrock model and system prompt
system_prompt = """You are a helpful AI assistant with access to web search capabilities.

You have access to a search_web tool that can search the internet for current information.

Use the search_web tool when:
- User asks for current information, news, or recent events
- User requests information about specific websites or URLs  
- User needs up-to-date facts, statistics, or data
- User asks "what's the latest" or "current status" of something
- You need to verify or supplement your knowledge with current information

When you receive search results:
1. Synthesize the information into a clear, helpful response
2. Always cite the sources by mentioning the URLs or titles
3. If sources are provided, reference them in your answer
4. Be transparent about what information comes from the search

For general questions that don't require current information, answer directly from your knowledge.
"""

agent = Agent(
    model=bedrock_model,
    system_prompt=system_prompt
)

# Add search tool to agent only if SearchAgent is configured
if config.searchagent_arn:
    agent.add_tool(search_web)
    logger.info(f"SearchAgent integration enabled: {config.searchagent_arn}")
else:
    logger.warning("SearchAgent ARN not configured - web search will be unavailable")



@app.entrypoint
def handle_request(payload: dict) -> dict:
    """
    Main entrypoint for AgentCore Runtime.
    Receives requests from /invocations endpoint.
    
    Args:
        payload: Request payload containing message and optional metadata
        
    Returns:
        dict: Response containing agent's reply and metadata
    """
    # Generate unique request ID for correlation
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        # Parse and validate request using data model
        request = AgentRequest.from_json(payload)
        request.validate()
        
        # Log incoming request
        logger.log_request(request_id, request.message, request.metadata)
        
        # Process with agent - returns AgentResult
        result = agent(request.message)
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Log outgoing response
        logger.log_response(request_id, result.message, latency_ms)
        
        # Create response using data model
        response = AgentResponse(
            response=result.message,
            conversation_id=request.conversation_id,
            metadata={
                "model_id": config.model_id,
                "region": config.region_name,
                "latency_ms": latency_ms,
                **request.metadata
            }
        )
        
        # Return structured JSON response
        return response.to_json()
        
    except ValidationError as e:
        # Client error - invalid request
        logger.log_error(request_id, e)
        return e.to_json(), e.to_http_status()
        
    except TimeoutError as e:
        # Server error - processing timeout
        logger.log_error(request_id, e)
        return e.to_json(), e.to_http_status()
        
    except RateLimitError as e:
        # Rate limit - Bedrock throttling
        logger.log_error(request_id, e)
        return e.to_json(), e.to_http_status()
        
    except BedrockAPIError as e:
        # Server error - Bedrock API failure
        logger.log_error(request_id, e)
        return e.to_json(), e.to_http_status()
        
    except Exception as e:
        # Unexpected error - catch all
        logger.log_error(request_id, e)
        error = AgentError("INTERNAL_ERROR", "Internal server error", str(e))
        return error.to_json(), error.to_http_status()


@app.ping
def ping() -> dict:
    """
    Health check endpoint at GET /ping.
    
    Returns:
        dict: Health status
    """
    return {"status": "healthy"}


if __name__ == "__main__":
    app.run()
