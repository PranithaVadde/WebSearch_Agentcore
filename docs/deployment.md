# Deployment Guide

## Production Deployment Options

### 1. AWS EC2 Deployment

Deploy SimpleChatbot on an EC2 instance with IAM role for Bedrock access.

#### Prerequisites

- EC2 instance (t3.small or larger recommended)
- IAM role with Bedrock permissions attached to instance
- Security group allowing inbound traffic on port 5000 (or your chosen port)

#### Steps

1. **Launch EC2 Instance**
```bash
# Connect to your instance
ssh -i your-key.pem ec2-user@your-instance-ip
```

2. **Install Dependencies**
```bash
# Update system
sudo yum update -y  # Amazon Linux
# or
sudo apt update && sudo apt upgrade -y  # Ubuntu

# Install Python 3.8+
sudo yum install python3 python3-pip -y  # Amazon Linux
# or
sudo apt install python3 python3-pip python3-venv -y  # Ubuntu

# Install git
sudo yum install git -y  # Amazon Linux
# or
sudo apt install git -y  # Ubuntu
```

3. **Clone and Setup**
```bash
# Clone repository
git clone <repository-url>
cd SimpleChatbot

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install application
pip install -e .
```

4. **Configure Environment**
```bash
# Create .env file
cp .env.example .env

# Edit configuration
nano .env
```

5. **Run with Gunicorn (Production WSGI Server)**
```bash
# Install gunicorn
pip install gunicorn

# Run application
gunicorn -w 4 -b 0.0.0.0:5000 simplechatbot.web.app:app
```

6. **Setup as System Service**

Create `/etc/systemd/system/simplechatbot.service`:

```ini
[Unit]
Description=SimpleChatbot Web Application
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/SimpleChatbot
Environment="PATH=/home/ec2-user/SimpleChatbot/venv/bin"
ExecStart=/home/ec2-user/SimpleChatbot/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 simplechatbot.web.app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable simplechatbot
sudo systemctl start simplechatbot
sudo systemctl status simplechatbot
```

### 2. AWS ECS/Fargate Deployment

Deploy as a containerized application using Docker and ECS.

#### Dockerfile

Create `Dockerfile` in project root:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml .
COPY MANIFEST.in .
COPY README.md .
COPY src/ src/

RUN pip install --no-cache-dir -e .
RUN pip install --no-cache-dir gunicorn

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "simplechatbot.web.app:app"]
```

#### Build and Push to ECR

```bash
# Build image
docker build -t simplechatbot .

# Tag for ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker tag simplechatbot:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/simplechatbot:latest

# Push to ECR
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/simplechatbot:latest
```

#### ECS Task Definition

```json
{
  "family": "simplechatbot",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "taskRoleArn": "arn:aws:iam::<account-id>:role/SimpleChatbotTaskRole",
  "executionRoleArn": "arn:aws:iam::<account-id>:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "simplechatbot",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/simplechatbot:latest",
      "portMappings": [
        {
          "containerPort": 5000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "AWS_REGION",
          "value": "us-east-1"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/simplechatbot",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### 3. AWS Lambda + API Gateway

Deploy as a serverless application using AWS Lambda.

#### Requirements

- Modify Flask app to work with AWS Lambda (use `aws-wsgi` or `mangum`)
- Package dependencies in Lambda layer or deployment package
- Configure API Gateway to route requests to Lambda

#### Lambda Handler

Create `lambda_handler.py`:

```python
from mangum import Mangum
from simplechatbot.web.app import app

handler = Mangum(app)
```

### 4. AWS Elastic Beanstalk

Deploy using Elastic Beanstalk for simplified management.

#### Steps

1. **Install EB CLI**
```bash
pip install awsebcli
```

2. **Initialize EB Application**
```bash
eb init -p python-3.11 simplechatbot --region us-east-1
```

3. **Create Environment**
```bash
eb create simplechatbot-env
```

4. **Deploy**
```bash
eb deploy
```

## Security Best Practices

### 1. IAM Permissions

Use least-privilege IAM policies:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": [
        "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-*"
      ]
    }
  ]
}
```

### 2. Network Security

- Use VPC with private subnets for application servers
- Place Application Load Balancer in public subnets
- Configure security groups to allow only necessary traffic
- Enable VPC Flow Logs for monitoring

### 3. HTTPS/TLS

- Use AWS Certificate Manager for SSL/TLS certificates
- Configure ALB to terminate SSL/TLS
- Redirect HTTP to HTTPS

### 4. Authentication

Add authentication to the web application:

```python
from flask import session, redirect, url_for
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/chat', methods=['POST'])
@login_required
def chat():
    # ... existing code
```

### 5. Rate Limiting

Implement rate limiting to prevent abuse:

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/chat', methods=['POST'])
@limiter.limit("10 per minute")
def chat():
    # ... existing code
```

## Monitoring and Logging

### 1. CloudWatch Logs

Configure application logging:

```python
import logging
import watchtower

# Configure CloudWatch handler
logger = logging.getLogger(__name__)
logger.addHandler(watchtower.CloudWatchLogHandler())
logger.setLevel(logging.INFO)

# Log requests
@app.before_request
def log_request():
    logger.info(f"Request: {request.method} {request.path}")
```

### 2. CloudWatch Metrics

Track custom metrics:

```python
import boto3

cloudwatch = boto3.client('cloudwatch')

def track_request():
    cloudwatch.put_metric_data(
        Namespace='SimpleChatbot',
        MetricData=[
            {
                'MetricName': 'ChatRequests',
                'Value': 1,
                'Unit': 'Count'
            }
        ]
    )
```

### 3. X-Ray Tracing

Enable AWS X-Ray for distributed tracing:

```python
from aws_xray_sdk.core import xray_recorder
from aws_xray_sdk.ext.flask.middleware import XRayMiddleware

xray_recorder.configure(service='SimpleChatbot')
XRayMiddleware(app, xray_recorder)
```

## Performance Optimization

### 1. Caching

Implement response caching for common queries:

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/models')
@cache.cached(timeout=3600)
def get_models():
    # ... existing code
```

### 2. Connection Pooling

Reuse Bedrock client connections:

```python
# In chatbot.py
_bedrock_clients = {}

def get_bedrock_client(region):
    if region not in _bedrock_clients:
        _bedrock_clients[region] = boto3.client(
            'bedrock-runtime',
            region_name=region
        )
    return _bedrock_clients[region]
```

### 3. Async Processing

Use async for non-blocking operations:

```python
from flask import Flask
from asgiref.wsgi import WsgiToAsgi

app = Flask(__name__)
asgi_app = WsgiToAsgi(app)
```

## Cost Optimization

1. **Choose Appropriate Models**: Use Haiku for simple tasks to reduce costs
2. **Implement Caching**: Cache responses for common queries
3. **Set Token Limits**: Configure appropriate max_tokens to control costs
4. **Monitor Usage**: Track Bedrock API calls and costs in AWS Cost Explorer
5. **Use Reserved Capacity**: Consider reserved capacity for predictable workloads

## Backup and Disaster Recovery

1. **Database Backups**: If storing conversation history, implement regular backups
2. **Configuration Backups**: Store configuration in version control
3. **Multi-Region Deployment**: Deploy in multiple regions for high availability
4. **Automated Failover**: Use Route 53 health checks and failover routing

## Scaling Considerations

1. **Horizontal Scaling**: Add more application instances behind load balancer
2. **Auto Scaling**: Configure auto-scaling based on CPU/memory metrics
3. **Database Scaling**: Use managed database services (RDS, DynamoDB) for conversation storage
4. **CDN**: Use CloudFront for static assets

## Maintenance

1. **Regular Updates**: Keep dependencies updated
2. **Security Patches**: Apply security patches promptly
3. **Log Rotation**: Configure log rotation to manage disk space
4. **Health Checks**: Implement comprehensive health check endpoints
5. **Backup Testing**: Regularly test backup and restore procedures


---

## AWS Bedrock AgentCore Runtime Deployment

**NEW:** Deploy SimpleChatbot using AWS Bedrock AgentCore Runtime for a fully managed, scalable agent infrastructure.

### Architecture Overview

**Traditional Architecture:**
```
Web GUI → chatbot.py → Bedrock API (direct boto3 calls)
```

**AgentCore Architecture:**
```
Web GUI → chatbot.py → AgentCore Runtime → Mainagent → Bedrock API
```

### Benefits

- ✅ **Fully Managed**: No server management required
- ✅ **Auto-Scaling**: Automatic scaling based on demand
- ✅ **Built-in Monitoring**: CloudWatch integration out of the box
- ✅ **Session Management**: Automatic conversation state management
- ✅ **Security**: IAM-based authentication, VPC support
- ✅ **Cost-Effective**: Pay only for what you use

### Quick Start

#### Prerequisites

1. Python 3.10+
2. AWS CLI configured
3. uv package manager
4. AWS account with Bedrock access

#### One-Command Deployment

**macOS/Linux:**
```bash
cd SimpleChatbot
chmod +x scripts/setup_main_agents.sh
./scripts/setup_main_agents.sh
uvx bedrock-agentcore-starter-toolkit launch
```

**Windows:**
```cmd
cd SimpleChatbot
scripts\setup_main_agents.bat
uvx bedrock-agentcore-starter-toolkit launch
```

### Detailed Setup

#### Step 1: Configure AWS Credentials

```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Enter your default region (e.g., us-east-1)
```

#### Step 2: Run Setup Script

The setup script will:
- Validate prerequisites (AWS CLI, uv, credentials)
- Install AgentCore CLI if needed
- Configure the agent for deployment
- Create necessary IAM roles automatically

```bash
# macOS/Linux
./scripts/setup_main_agents.sh

# Windows
scripts\setup_main_agents.bat
```

#### Step 3: Deploy to AWS

```bash
# Deploy agent to AWS
uvx bedrock-agentcore-starter-toolkit launch

# Check deployment status
uvx bedrock-agentcore-starter-toolkit status
```

#### Step 4: Test Your Agent

```bash
# Simple test
uvx bedrock-agentcore-starter-toolkit invoke '{"message": "Hello, how are you?"}'

# With conversation ID
uvx bedrock-agentcore-starter-toolkit invoke \
  '{"message": "What is AI?", "conversation_id": "session-123"}'
```

### Configuration Options

#### Environment Variables

Configure the agent using environment variables:

```bash
export MODEL_ID="us.anthropic.claude-sonnet-4-5-20250929-v1:0"
export AWS_REGION="us-east-1"
export MAX_TOKENS="4096"
export TEMPERATURE="0.7"
export SYSTEM_PROMPT="You are a helpful AI assistant."
```

Or create a `.env` file in the `agents/mainagent/` directory.

#### Memory Configuration

Enable conversation memory:

```bash
uvx bedrock-agentcore-starter-toolkit configure \
  --memory-type session \
  --memory-ttl 3600
```

#### VPC Deployment

Deploy in a VPC for enhanced security:

```bash
uvx bedrock-agentcore-starter-toolkit configure \
  --vpc-id vpc-xxxxx \
  --subnet-ids subnet-xxxxx,subnet-yyyyy \
  --security-group-ids sg-xxxxx
```

### Local Testing

Test your agent locally before deploying:

```bash
# Start local agent
uvx bedrock-agentcore-starter-toolkit launch --local

# In another terminal, test the agent
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, world!"}'

# Test health endpoint
curl http://localhost:8080/ping
```

### Monitoring

#### CloudWatch Logs

View agent logs in real-time:

```bash
# Tail logs
aws logs tail /aws/bedrock/agentcore/mainagent --follow

# View recent logs
aws logs tail /aws/bedrock/agentcore/mainagent --since 1h

# Filter by event type
aws logs tail /aws/bedrock/agentcore/mainagent \
  --filter-pattern '{ $.event_type = "error" }'
```

#### Structured Logs

The agent emits structured JSON logs:

```json
{
  "timestamp": "2026-02-14T10:30:00.000Z",
  "event_type": "request",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "User's message",
  "metadata": {}
}
```

Event types:
- `request`: Incoming requests
- `response`: Outgoing responses
- `error`: Errors and exceptions

### AgentCore CLI Commands

```bash
# Configure agent
uvx bedrock-agentcore-starter-toolkit configure

# Deploy to AWS
uvx bedrock-agentcore-starter-toolkit launch

# Deploy locally
uvx bedrock-agentcore-starter-toolkit launch --local

# Invoke agent
uvx bedrock-agentcore-starter-toolkit invoke '{"message": "Hello"}'

# Check status
uvx bedrock-agentcore-starter-toolkit status

# Destroy agent
uvx bedrock-agentcore-starter-toolkit destroy
```

### IAM Permissions

Required IAM permissions for deployment:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:CreateAgent",
        "bedrock:UpdateAgent",
        "bedrock:DeleteAgent",
        "bedrock:GetAgent",
        "bedrock:InvokeAgent",
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream",
        "iam:CreateRole",
        "iam:AttachRolePolicy",
        "iam:PassRole",
        "s3:PutObject",
        "s3:GetObject",
        "codebuild:StartBuild",
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "*"
    }
  ]
}
```

### Cost Estimate

Typical costs for moderate usage:
- **AgentCore Runtime**: ~$0.10/hour when active
- **Bedrock API**: ~$0.003 per 1K input tokens, ~$0.015 per 1K output tokens
- **CloudWatch Logs**: ~$0.50/GB ingested
- **S3 Storage**: ~$0.023/GB/month

**Example:** 1000 requests/day ≈ $5-10/month

### Troubleshooting

#### Common Issues

1. **"AWS CLI not found"**
   ```bash
   # Install AWS CLI
   curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
   unzip awscliv2.zip
   sudo ./aws/install
   ```

2. **"uv not found"**
   ```bash
   # Install uv
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **"Model access denied"**
   - Go to AWS Bedrock console
   - Navigate to "Model access"
   - Request access to Claude Sonnet 4.5
   - Wait for approval (usually instant)

4. **"Deployment failed"**
   ```bash
   # Check logs
   uvx bedrock-agentcore-starter-toolkit status --verbose
   
   # Check CodeBuild logs
   aws codebuild list-builds
   ```

### Additional Resources

- [AgentCore Quick Start Guide](../scripts/QUICK_START.md)
- [AgentCore Full Documentation](../scripts/README.md)
- [AWS Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock-agentcore/)
- [Strands Agents Documentation](https://strandsagents.com/)

---

## SearchAgent Deployment

**NEW:** Deploy the SearchAgent specialist for web search capabilities using Tavily API.

### Overview

SearchAgent is a specialized A2A (Agent-to-Agent) service that provides web search functionality to SimpleChatbot. It follows the orchestrator-specialist pattern where the Mainagent delegates search requests to the SearchAgent.

**Architecture:**
```
User → Web GUI → Mainagent → SearchAgent → Tavily API
```

### Prerequisites

1. **Tavily API Key**: Sign up at [tavily.com](https://tavily.com) and get your API key
2. **AWS CLI**: Configured with credentials
3. **uv Package Manager**: Installed on your system
4. **Mainagent Deployed**: Mainagent must be deployed first

### Quick Deploy

**macOS/Linux:**
```bash
# Set Tavily API key
export TAVILY_API_KEY="your-tavily-api-key-here"

# Run setup script
cd SimpleChatbot
chmod +x scripts/setup_search_agent.sh
./scripts/setup_search_agent.sh
```

**Windows:**
```cmd
# Set Tavily API key
set TAVILY_API_KEY=your-tavily-api-key-here

# Run setup script
cd SimpleChatbot
scripts\setup_search_agent.bat
```

The script will:
1. Validate prerequisites (AWS CLI, uv, Tavily API key)
2. Install AgentCore CLI if needed
3. Configure the SearchAgent
4. Deploy to AWS Bedrock AgentCore Runtime
5. Output the SearchAgent URL

### Manual Deployment

```bash
# Install AgentCore CLI
uvx bedrock-agentcore-starter-toolkit

# Navigate to SearchAgent directory
cd agents/searchagent

# Configure SearchAgent
agentcore configure \
  --entrypoint search_agent.py \
  --protocol A2A \
  --deployment-type direct_code_deploy \
  --runtime PYTHON_3_13 \
  --non-interactive

# Deploy with environment variables
agentcore launch --env TAVILY_API_KEY=$TAVILY_API_KEY

# Get SearchAgent URL
agentcore status
```

### Integrate with Mainagent

After deploying SearchAgent, update Mainagent to use it:

```bash
# Get SearchAgent URL from deployment output
export SEARCHAGENT_URL="https://your-searchagent-url"

# Redeploy Mainagent with SearchAgent URL
cd agents/mainagent
agentcore launch --env SEARCHAGENT_URL=$SEARCHAGENT_URL
```

### Environment Variables

**SearchAgent:**
| Variable | Required | Description |
|----------|----------|-------------|
| `TAVILY_API_KEY` | Yes | Tavily API key for web search |
| `AGENTCORE_RUNTIME_URL` | Yes | Auto-set by AgentCore |
| `AWS_REGION` | Yes | AWS region (default: us-east-1) |
| `MODEL_ID` | No | Bedrock model ID (default: Claude Sonnet 4.5) |

**Mainagent:**
| Variable | Required | Description |
|----------|----------|-------------|
| `SEARCHAGENT_URL` | Yes | SearchAgent A2A endpoint URL |
| `AWS_REGION` | Yes | AWS region (default: us-east-1) |

### IAM Permissions

**SearchAgent Execution Role:**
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
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:log-group:/aws/bedrock/agentcore/searchagent*"
    }
  ]
}
```

**Mainagent Execution Role (Additional):**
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

### Verify Deployment

```bash
# Check SearchAgent status
cd agents/searchagent
agentcore status

# Test health endpoint
curl https://your-searchagent-url/ping

# View Agent Card
curl https://your-searchagent-url/.well-known/agent-card.json

# Test search functionality
agentcore invoke '{
  "jsonrpc": "2.0",
  "method": "search",
  "params": {
    "query": "latest AI news",
    "tool": "tavily_search"
  },
  "id": "test-1"
}'
```

### Monitoring

**CloudWatch Logs:**
```bash
# Tail SearchAgent logs
aws logs tail /aws/bedrock/agentcore/searchagent --follow

# Filter errors
aws logs tail /aws/bedrock/agentcore/searchagent \
  --filter-pattern '{ $.event_type = "error" }'

# View Tavily API calls
aws logs tail /aws/bedrock/agentcore/searchagent \
  --filter-pattern '{ $.event_type = "tavily_call" }'
```

**Metrics:**
- Request count
- Latency (p50, p99)
- Error rate
- Tavily API call duration

### Troubleshooting

**Issue: "TAVILY_API_KEY not found"**
```bash
# Solution: Set environment variable before deployment
export TAVILY_API_KEY="your-key"
./scripts/setup_search_agent.sh
```

**Issue: "Model access denied"**
```bash
# Solution: Request Bedrock model access
# 1. Go to AWS Bedrock console
# 2. Navigate to "Model access"
# 3. Request access to Claude Sonnet 4.5
```

**Issue: "A2A authentication failed"**
```bash
# Solution: Grant Mainagent permission to invoke SearchAgent
# Add IAM policy to Mainagent execution role (see IAM Permissions above)
```

**Issue: "Tavily API timeout"**
```bash
# Solution: Check Tavily service status
# The agent automatically retries with exponential backoff (3 attempts)
# If persistent, check CloudWatch logs for details
```

### Cost Estimate

**Per 1000 Search Requests:**
- AgentCore Runtime: $0.20 (~2 hours active)
- Bedrock API: $0.50 (Claude Sonnet 4.5)
- Tavily API: $1.00 ($0.001 per request)
- CloudWatch Logs: $0.10 (~1GB)
- **Total: ~$1.80 per 1000 requests**

### Additional Resources

- [SearchAgent README](../agents/searchagent/README.md)
- [Multi-Agent Architecture](multi-agent-architecture.md)
- [Tavily API Documentation](https://docs.tavily.com)

---

**Recommendation:** For new deployments, we recommend using AWS Bedrock AgentCore Runtime for its simplicity, scalability, and built-in features. For existing deployments, the traditional EC2/ECS options remain fully supported.
