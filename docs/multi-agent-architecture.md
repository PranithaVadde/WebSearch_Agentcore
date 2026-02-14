# Multi-Agent Architecture

## Overview

SimpleChatbot implements a multi-agent architecture using the **orchestrator-specialist pattern**. This design separates concerns by having a central orchestrator (Mainagent) that delegates specialized tasks to specialist agents (SearchAgent) via the A2A (Agent-to-Agent) protocol.

### Architecture Benefits

- **Separation of Concerns**: Each agent focuses on a specific capability
- **Scalability**: Agents can scale independently based on demand
- **Maintainability**: Changes to one agent don't affect others
- **Extensibility**: New specialist agents can be added without modifying existing ones
- **Resilience**: Failure in one agent doesn't cascade to others

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interfaces                          │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │   Web GUI        │         │   CLI Interface  │         │
│  │  (Flask + JS)    │         │  (Rich Console)  │         │
│  └────────┬─────────┘         └────────┬─────────┘         │
└───────────┼──────────────────────────────┼──────────────────┘
            │                              │
            └──────────────┬───────────────┘
                           │
            ┌──────────────▼───────────────┐
            │     SimpleChatbot Core       │
            │   (chatbot.py + config.py)   │
            └──────────────┬───────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼────────┐  ┌──────▼──────┐  ┌───────▼────────┐
│  Mainagent     │  │ SearchAgent │  │  Future Agent  │
│ (Orchestrator) │  │ (Specialist)│  │  (Specialist)  │
└───────┬────────┘  └──────┬──────┘  └───────┬────────┘
        │                  │                  │
        │    A2A Protocol  │                  │
        └──────────────────┘                  │
        │                                     │
┌───────▼────────┐  ┌──────▼──────┐  ┌───────▼────────┐
│  AWS Bedrock   │  │  Tavily API │  │  Other APIs    │
│   (Claude)     │  │ (Web Search)│  │                │
└────────────────┘  └─────────────┘  └────────────────┘
```

## Orchestrator-Specialist Pattern

### Mainagent (Orchestrator)

**Role**: Central coordinator that receives user requests and delegates to specialists.

**Responsibilities:**
- Receive and parse user queries
- Determine which specialist agent(s) to invoke
- Coordinate multiple agent calls if needed
- Aggregate responses from specialists
- Format final response to user
- Maintain conversation context

**Key Characteristics:**
- Stateless (conversation state managed by AgentCore)
- General-purpose reasoning
- No specialized domain knowledge
- Delegates complex tasks to specialists

**System Prompt:**
```
You are a helpful AI assistant with access to specialized agents.

When users ask for current information, news, or web research, use the SearchAgent.
The SearchAgent provides:
- tavily_search: General web search
- tavily_extract: Extract content from URLs
- tavily_crawl: Crawl websites
- tavily_map: Map search relationships

Always cite sources from SearchAgent responses.
```

### SearchAgent (Specialist)

**Role**: Specialized agent for web search and information retrieval.

**Responsibilities:**
- Process search requests from Mainagent
- Execute Tavily API calls
- Synthesize search results
- Return structured responses with sources
- Handle search-specific errors

**Key Characteristics:**
- Stateless (no conversation memory)
- Domain-specific (web search only)
- Exposes A2A protocol endpoint
- Independent scaling

**Specialization:**
- Web search expertise
- Source validation
- Result ranking
- Content extraction

### Future Specialists

The architecture supports adding new specialist agents:

**Potential Specialists:**
- **DataAgent**: Database queries and analytics
- **CodeAgent**: Code generation and analysis
- **ImageAgent**: Image generation and analysis
- **DocumentAgent**: Document processing and summarization

## A2A Communication Flow

### Request Flow

```mermaid
sequenceDiagram
    participant User
    participant WebGUI
    participant Mainagent
    participant SearchAgent
    participant Tavily
    participant Bedrock

    User->>WebGUI: "What's the latest news on AI?"
    WebGUI->>Mainagent: POST /invocations
    Mainagent->>Bedrock: Process query
    Bedrock-->>Mainagent: Determine search needed
    
    Note over Mainagent,SearchAgent: A2A Protocol (IAM Auth)
    Mainagent->>SearchAgent: POST / (JSON-RPC 2.0)
    SearchAgent->>Bedrock: Process search request
    Bedrock-->>SearchAgent: Generate search query
    
    Note over SearchAgent,Tavily: API Key Auth
    SearchAgent->>Tavily: tavily_search
    Tavily-->>SearchAgent: Search results
    
    SearchAgent->>Bedrock: Synthesize results
    Bedrock-->>SearchAgent: Formatted response
    SearchAgent-->>Mainagent: Response + sources
    
    Mainagent-->>WebGUI: Final response
    WebGUI-->>User: Display with source links
```

### A2A Protocol Details

**Protocol**: JSON-RPC 2.0 over HTTP  
**Transport**: HTTPS  
**Authentication**: AWS IAM (SigV4 signing)  
**Format**: JSON

#### Request Structure

```json
{
  "jsonrpc": "2.0",
  "method": "search",
  "params": {
    "query": "user's search query",
    "tool": "tavily_search",
    "options": {
      "search_depth": "advanced"
    }
  },
  "id": "request-uuid"
}
```

#### Response Structure

```json
{
  "jsonrpc": "2.0",
  "result": {
    "response": "Synthesized answer...",
    "sources": [
      {
        "url": "https://example.com",
        "title": "Article Title",
        "snippet": "Relevant excerpt...",
        "score": 0.95
      }
    ],
    "metadata": {
      "tool_used": "tavily_search",
      "latency_ms": 1250
    }
  },
  "id": "request-uuid"
}
```

#### Error Structure

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32603,
    "message": "Internal error",
    "data": {
      "request_id": "uuid",
      "details": "Error description"
    }
  },
  "id": "request-uuid"
}
```

### Error Codes

| Code | Meaning | Description |
|------|---------|-------------|
| -32700 | Parse error | Invalid JSON |
| -32600 | Invalid Request | Not JSON-RPC 2.0 format |
| -32601 | Method not found | Unknown method |
| -32602 | Invalid params | Invalid parameters |
| -32603 | Internal error | Server error |

## Authentication Mechanisms

### 1. Agent-to-Agent Authentication (IAM)

**Method**: AWS Identity and Access Management (IAM)  
**Protocol**: AWS Signature Version 4 (SigV4)  
**Scope**: Mainagent → SearchAgent

**How It Works:**
1. Mainagent has an IAM execution role
2. When calling SearchAgent, Mainagent signs the request with SigV4
3. SearchAgent validates the signature using AWS IAM
4. No API keys or tokens needed

**IAM Policy (Mainagent):**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "bedrock:InvokeAgent",
      "Resource": "arn:aws:bedrock:*:*:agent/searchagent-*"
    }
  ]
}
```

**Benefits:**
- No credential management
- Automatic rotation
- Fine-grained permissions
- Audit trail in CloudTrail

### 2. Tavily API Authentication (API Key)

**Method**: API Key  
**Header**: `X-API-Key: your-tavily-api-key`  
**Scope**: SearchAgent → Tavily API

**How It Works:**
1. Tavily API key stored in environment variable
2. SearchAgent includes key in HTTP header
3. Tavily validates the key

**Security:**
- Key stored in environment (not in code)
- Passed to AgentCore via `--env` flag
- Never logged or exposed

### 3. Bedrock API Authentication (IAM)

**Method**: AWS IAM (automatic)  
**Scope**: Both agents → Bedrock API

**How It Works:**
1. AgentCore Runtime provides IAM credentials to agents
2. Agents use boto3 which automatically handles authentication
3. No explicit credentials needed in code

**IAM Policy (Agent Execution Role):**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "arn:aws:bedrock:*::foundation-model/anthropic.claude-*"
    }
  ]
}
```

## Deployment Architecture

### AgentCore Runtime

Both agents are deployed on AWS Bedrock AgentCore Runtime:

```
┌─────────────────────────────────────────────────────────┐
│                  AWS Bedrock AgentCore                   │
│                                                          │
│  ┌──────────────────────┐  ┌──────────────────────┐   │
│  │  Mainagent Runtime   │  │ SearchAgent Runtime  │   │
│  │                      │  │                      │   │
│  │  ┌────────────────┐ │  │  ┌────────────────┐ │   │
│  │  │  Python 3.13   │ │  │  │  Python 3.13   │ │   │
│  │  │  Runtime       │ │  │  │  Runtime       │ │   │
│  │  └────────────────┘ │  │  └────────────────┘ │   │
│  │                      │  │                      │   │
│  │  ┌────────────────┐ │  │  ┌────────────────┐ │   │
│  │  │  Agent Code    │ │  │  │  Agent Code    │ │   │
│  │  │  (Direct Zip)  │ │  │  │  (Direct Zip)  │ │   │
│  │  └────────────────┘ │  │  └────────────────┘ │   │
│  │                      │  │                      │   │
│  │  ┌────────────────┐ │  │  ┌────────────────┐ │   │
│  │  │  IAM Role      │ │  │  │  IAM Role      │ │   │
│  │  └────────────────┘ │  │  └────────────────┘ │   │
│  └──────────────────────┘  └──────────────────────┘   │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │           CloudWatch Logs & Metrics               │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### Deployment Method

**Type**: Direct Code Deploy  
**Runtime**: Python 3.13  
**Package**: Zip file with dependencies  
**No Docker required**

**Deployment Steps:**
1. `agentcore configure` - Configure agent settings
2. `agentcore launch` - Deploy to AWS
3. AgentCore creates:
   - S3 bucket for code
   - IAM execution role
   - Runtime environment
   - CloudWatch log groups

### Network Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      Internet                            │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ HTTPS
                         │
┌────────────────────────▼────────────────────────────────┐
│                  Application Load Balancer               │
│                    (Optional - for Web GUI)              │
└────────────────────────┬────────────────────────────────┘
                         │
                         │
┌────────────────────────▼────────────────────────────────┐
│                    AWS VPC (Optional)                    │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │         AgentCore Runtime (Public Mode)          │  │
│  │                                                   │  │
│  │  ┌──────────────┐         ┌──────────────┐     │  │
│  │  │  Mainagent   │◄───────►│ SearchAgent  │     │  │
│  │  │              │  A2A    │              │     │  │
│  │  └──────┬───────┘         └──────┬───────┘     │  │
│  │         │                        │             │  │
│  └─────────┼────────────────────────┼─────────────┘  │
│            │                        │                 │
└────────────┼────────────────────────┼─────────────────┘
             │                        │
             │                        │
    ┌────────▼────────┐      ┌────────▼────────┐
    │  AWS Bedrock    │      │   Tavily API    │
    │  (Claude)       │      │  (External)     │
    └─────────────────┘      └─────────────────┘
```

## Scaling Considerations

### Horizontal Scaling

Both agents are stateless and can scale horizontally:

**Mainagent Scaling:**
- AgentCore auto-scales based on request volume
- Each instance handles independent requests
- No shared state between instances
- Conversation state managed by AgentCore memory

**SearchAgent Scaling:**
- Independent scaling from Mainagent
- Scales based on search request volume
- No coordination needed between instances
- Stateless design enables unlimited scaling

### Vertical Scaling

**Resource Allocation:**
- CPU: Auto-allocated by AgentCore
- Memory: Configurable (default: 1GB per agent)
- Timeout: Configurable (Mainagent: 300s, SearchAgent: 300s)

### Performance Optimization

**Caching:**
- Consider caching common search queries
- Cache Tavily results for repeated queries
- TTL: 1 hour for news, 24 hours for general info

**Connection Pooling:**
- Reuse HTTP connections to Tavily
- Reuse Bedrock client connections
- Reduces latency and overhead

**Async Processing:**
- Use async/await for I/O operations
- Parallel Tavily calls when possible
- Non-blocking Bedrock API calls

## Monitoring and Observability

### CloudWatch Integration

**Logs:**
- Structured JSON logs from both agents
- Automatic log group creation
- Retention: 30 days (configurable)

**Metrics:**
- Request count per agent
- Latency per agent
- Error rate per agent
- Tavily API call duration

**Alarms:**
- High error rate (>5%)
- High latency (>10s p99)
- Tavily API failures
- Agent health check failures

### Structured Logging

**Log Format:**
```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "event_type": "request|response|error|tavily_call",
  "request_id": "uuid",
  "agent": "mainagent|searchagent",
  "message": "Event description",
  "metadata": {
    "latency_ms": 1250,
    "tool": "tavily_search",
    "status": "success"
  }
}
```

**Event Types:**
- `request`: Incoming requests
- `response`: Outgoing responses
- `error`: Errors and exceptions
- `tavily_call`: Tavily API calls
- `a2a_call`: Agent-to-agent calls

### Tracing

**Request Tracing:**
- Each request has a unique `request_id`
- Request ID propagated across agents
- Enables end-to-end tracing
- Correlate logs across agents

**Example Trace:**
```
[Mainagent] request_id=abc123 event=request message="User query"
[Mainagent] request_id=abc123 event=a2a_call target=searchagent
[SearchAgent] request_id=abc123 event=request message="Search request"
[SearchAgent] request_id=abc123 event=tavily_call tool=tavily_search
[SearchAgent] request_id=abc123 event=response latency=1250ms
[Mainagent] request_id=abc123 event=response latency=2500ms
```

## Security Best Practices

### 1. Principle of Least Privilege

Each agent has minimal IAM permissions:

**Mainagent:**
- Invoke SearchAgent only
- Invoke Bedrock models only
- Write to CloudWatch logs only

**SearchAgent:**
- Invoke Bedrock models only
- Write to CloudWatch logs only
- No permission to invoke other agents

### 2. Network Security

**Public Mode (Default):**
- Agents accessible via HTTPS
- IAM authentication required
- No public internet access from agents

**VPC Mode (Optional):**
- Agents in private subnets
- NAT Gateway for outbound traffic
- VPC endpoints for AWS services
- Security groups for access control

### 3. Secrets Management

**Environment Variables:**
- Tavily API key in environment (not code)
- No hardcoded credentials
- Secrets not logged

**AWS Secrets Manager (Optional):**
```python
import boto3

def get_tavily_key():
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId='tavily-api-key')
    return response['SecretString']
```

### 4. Input Validation

**Request Validation:**
- Validate JSON-RPC 2.0 format
- Validate query length (<5000 chars)
- Validate tool names (whitelist)
- Sanitize user input

**Response Validation:**
- Validate source URLs (HTTPS only)
- Sanitize HTML in snippets
- Validate JSON structure

### 5. Error Handling

**Error Sanitization:**
- Don't expose internal errors to users
- Log full errors internally
- Return generic error messages
- Include request ID for support

## Cost Optimization

### Cost Breakdown

**Per 1000 Requests:**

| Component | Cost | Notes |
|-----------|------|-------|
| AgentCore Runtime | $0.20 | ~2 hours active time |
| Bedrock (Mainagent) | $0.50 | Input + output tokens |
| Bedrock (SearchAgent) | $0.50 | Input + output tokens |
| Tavily API | $1.00 | $0.001 per request |
| CloudWatch Logs | $0.10 | ~1GB logs |
| **Total** | **$2.30** | **Per 1000 requests** |

### Optimization Strategies

1. **Cache Common Queries**: Reduce Tavily API calls
2. **Use Haiku for Simple Tasks**: Lower Bedrock costs
3. **Batch Requests**: Reduce overhead
4. **Optimize Prompts**: Reduce token usage
5. **Set Token Limits**: Control max response size

## Future Enhancements

### Planned Features

1. **Multi-Agent Coordination**: Mainagent coordinates multiple specialists in parallel
2. **Agent Registry**: Dynamic agent discovery and registration
3. **Streaming Responses**: Real-time streaming from specialists
4. **Agent Versioning**: Deploy multiple versions of agents
5. **Circuit Breaker**: Automatic failover when agent is unhealthy

### Potential Specialists

1. **DataAgent**: SQL queries, analytics, data visualization
2. **CodeAgent**: Code generation, analysis, debugging
3. **ImageAgent**: Image generation, analysis, OCR
4. **DocumentAgent**: PDF processing, summarization, extraction
5. **MemoryAgent**: Long-term memory, knowledge base, RAG

## Conclusion

The multi-agent architecture provides a scalable, maintainable, and extensible foundation for SimpleChatbot. By separating concerns into orchestrator and specialist agents, the system can grow to support new capabilities without increasing complexity.

**Key Takeaways:**
- Orchestrator-specialist pattern enables specialization
- A2A protocol provides standard communication
- IAM authentication eliminates credential management
- Stateless design enables horizontal scaling
- Structured logging provides observability
- AgentCore Runtime simplifies deployment

## Additional Resources

- [SearchAgent README](../agents/searchagent/README.md)
- [Deployment Guide](deployment.md)
- [AWS Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html)
- [Strands Agents Framework](https://github.com/aws-samples/strands-agents)
- [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification)
