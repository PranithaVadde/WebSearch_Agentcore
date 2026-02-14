<div align="center">

# 🤖 SimpleChatbot with AgentCore Deployment

### Enterprise-Grade AI Chatbot Powered by Amazon Bedrock

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![AWS Bedrock](https://img.shields.io/badge/AWS-Bedrock-orange.svg)](https://aws.amazon.com/bedrock/)
[![AgentCore](https://img.shields.io/badge/AWS-AgentCore-orange.svg)](https://aws.amazon.com/bedrock/agents/)
[![Flask](https://img.shields.io/badge/Flask-3.1.0-lightgrey.svg)](https://flask.palletsprojects.com/)
[![Production Ready](https://img.shields.io/badge/status-production%20ready-brightgreen.svg)]()

[Features](#-features) • [Quick Start](#-quick-start) • [Installation](#-installation) • [AgentCore Deployment](#-agentcore-deployment) • [Documentation](#-documentation)

</div>

---

## 📋 Overview

SimpleChatbot is an enterprise-grade conversational AI application that leverages Amazon Bedrock's Anthropic Claude models with AWS AgentCore Runtime integration. Built with Python, Flask, and Strands Agents framework, it provides both modern web and CLI interfaces for seamless AI interactions.

### 🎯 Key Highlights

- **Production-Ready Architecture**: Enterprise-grade design following AWS and Python best practices
- **AgentCore Integration**: Fully configured for AWS Bedrock AgentCore Runtime deployment
- **Multiple AI Models**: Claude Sonnet 4.5, Sonnet 4, Haiku 3.5, and Opus 4 support
- **Dual Interface**: Professional web GUI and efficient CLI
- **Security First**: No hardcoded credentials, environment-based configuration
- **Cross-Platform**: Windows, macOS, and Linux support with automated scripts
- **SSL/TLS Ready**: Certificate validation with certifi for secure connections

## 🏗️ Architecture

### Multi-Agent Architecture

SimpleChatbot uses an **orchestrator-specialist pattern** with multiple AI agents:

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
│  Mainagent     │  │ SearchAgent │  │  AgentCore     │
│ (Orchestrator) │  │ (Specialist)│  │   Runtime      │
└───────┬────────┘  └──────┬──────┘  └────────────────┘
        │                  │
        │    A2A Protocol  │
        └──────────────────┘
        │                  │
┌───────▼────────┐  ┌──────▼──────┐
│  AWS Bedrock   │  │  Tavily API │
│   (Claude)     │  │ (Web Search)│
└────────────────┘  └─────────────┘
```

**Agents:**
- **Mainagent (Orchestrator)**: Coordinates user requests and delegates to specialists
- **SearchAgent (Specialist)**: Provides web search capabilities using Tavily API
- **A2A Protocol**: JSON-RPC 2.0 over HTTP with IAM authentication


## ✨ Features

### 🎨 Web Interface
- Modern, responsive UI with Amazon color scheme
- Real-time chat with streaming responses
- Model selector for switching between Claude variants
- Conversation history with context preservation
- **Web search with clickable source links**
- Mobile-optimized design
- Comprehensive error handling and user feedback
- Loading states and progress indicators

### 💻 CLI Interface
- Rich terminal UI with syntax highlighting
- Markdown rendering for formatted responses
- Quick testing and development workflow
- Minimal resource footprint
- Session-based conversation history

### 🔍 Web Search Capabilities
- **Web search toggle** in the UI for enabling/disabling search
- **Real-time web search** powered by Tavily API
- **Source citations** with clickable links in web interface
- **Search indicator** showing when web search is active
- **Four specialized tools**:
  - `tavily_search`: Advanced web search
  - `tavily_extract`: Extract content from URLs
  - `tavily_crawl`: Crawl and analyze websites
  - `tavily_map`: Map search result relationships
- **Automatic source validation** and ranking
- **Multi-agent architecture** with SearchAgent specialist
- **Session persistence** for toggle state

### 🔧 AgentCore Integration
- **Multi-Agent Architecture**: Orchestrator-specialist pattern
- **Mainagent Implementation**: Built with Strands Agents framework
- **SearchAgent Integration**: Specialized web search agent via A2A protocol
- **Direct Code Deploy**: Python 3.13 runtime support
- **Structured Logging**: CloudWatch-compatible JSON logging
- **Error Handling**: Comprehensive exception management with retry logic
- **Memory Management**: Short-term memory (STM_ONLY) with 30-day retention
- **Observability**: CloudWatch logs and metrics integration
- **IAM Authorization**: Secure identity-based access control
- **A2A Protocol**: JSON-RPC 2.0 for agent-to-agent communication

### 🛡️ Security & Reliability
- Environment-based credential management
- SSL/TLS certificate validation with certifi
- Input sanitization and validation
- Exponential backoff retry mechanism
- Comprehensive error recovery
- No hardcoded secrets or credentials

### 📊 Technical Excellence
- Type-safe codebase with full type hints
- PEP 8 compliant code style
- Modular architecture with clear separation of concerns
- Extensive inline documentation
- Production-ready error handling
- Cross-platform compatibility


## 🚀 Quick Start

### Prerequisites

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Runtime environment |
| AWS Account | - | Bedrock access |
| AWS CLI | Latest | Credential management |
| uv | Latest | AgentCore CLI (optional) |
| Git | Latest | Repository cloning |
| Tavily API Key | - | Web search (optional) |

### AWS Setup

1. **Enable Bedrock Models**
   ```bash
   # Navigate to AWS Console → Amazon Bedrock → Model access
   # Request access to Anthropic Claude models
   ```

2. **Configure AWS Credentials**
   ```bash
   # Option 1: AWS CLI
   aws configure
   
   # Option 2: Environment variables (see scripts/set_aws_credentials.*.example)
   # Option 3: IAM role (for EC2/ECS/Lambda)
   ```

3. **Required IAM Permissions**
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [{
       "Effect": "Allow",
       "Action": [
         "bedrock:InvokeModel",
         "bedrock:InvokeModelWithResponseStream"
       ],
       "Resource": "arn:aws:bedrock:*::foundation-model/anthropic.claude*"
     }]
   }
   ```

### Installation

#### Option 1: Quick Start (Recommended)

```bash
# Clone repository
git clone https://github.com/PranithaVadde/SimpleChatbot-AgentcoreDeployed.git
cd SimpleChatbot-AgentcoreDeployed

# Configure AWS credentials
# Windows
copy scripts\set_aws_credentials.bat.example scripts\set_aws_credentials.bat
notepad scripts\set_aws_credentials.bat

# Linux/macOS
cp scripts/set_aws_credentials.sh.example scripts/set_aws_credentials.sh
nano scripts/set_aws_credentials.sh

# Run web interface (auto-installs dependencies)
# Windows
scripts\run_web.bat

# Linux/macOS
chmod +x scripts/run_web.sh
./scripts/run_web.sh
```

Access the application at `http://localhost:5000`

### SearchAgent Quick Start (Optional)

Enable web search capabilities by deploying the SearchAgent:

**Prerequisites:**
1. Get a Tavily API key from [tavily.com](https://tavily.com)
2. Mainagent must be deployed first

**Deploy SearchAgent:**

```bash
# Set Tavily API key
export TAVILY_API_KEY="your-tavily-api-key"

# Windows
set TAVILY_API_KEY=your-tavily-api-key

# Run setup script
# Linux/macOS
chmod +x scripts/setup_search_agent.sh
./scripts/setup_search_agent.sh

# Windows
scripts\setup_search_agent.bat
```

**Integrate with Mainagent:**

```bash
# Get SearchAgent URL from deployment output
export SEARCHAGENT_URL="https://your-searchagent-url"

# Redeploy Mainagent with SearchAgent URL
cd agents/mainagent
agentcore launch --env SEARCHAGENT_URL=$SEARCHAGENT_URL
```

**Test Web Search:**

Ask the chatbot questions like:
- "What's the latest news on AI?"
- "Search for quantum computing breakthroughs"
- "What are the current trends in machine learning?"

The chatbot will use SearchAgent to fetch real-time information and display clickable source links.

#### Option 2: Manual Installation

```bash
# Create virtual environment
python -m venv venv_new

# Activate virtual environment
# Windows
venv_new\Scripts\activate
# Linux/macOS
source venv_new/bin/activate

# Install package
pip install -e .

# Run application
python -m simplechatbot.web.app
```


## 🎯 Usage

### Web Interface

```bash
# Windows
scripts\run_web.bat

# Linux/macOS
./scripts/run_web.sh
```

**Features:**
- Select Claude model from dropdown (Sonnet 4.5, Sonnet 4, Haiku 3.5, Opus 4)
- **Toggle web search** on/off with the slider in the header
- Type message and press Enter or click Send
- View formatted conversation history with source links (when web search enabled)
- Real-time loading indicators and search status
- Error notifications with actionable messages
- Mobile-responsive design

**Keyboard Shortcuts:**
- `Enter`: Send message
- `Shift + Enter`: New line

### CLI Interface

```bash
# Windows
scripts\run.bat

# Linux/macOS
./scripts/run.sh

# Direct invocation
python -m simplechatbot.cli
```

**Commands:**
- Type message and press Enter
- `quit`, `exit`, or `bye`: End session
- Conversation context maintained during session

### Programmatic Usage

```python
from simplechatbot import SimpleChatbot

# Initialize with specific model
chatbot = SimpleChatbot(model_key="sonnet-4.5", region="us-east-1")

# Single interaction
response = chatbot.get_response("Explain quantum computing")
print(response)

# Conversation with context
response = chatbot.get_response("Can you simplify that?")
print(response)

# Custom parameters
response = chatbot.get_response(
    "Write a haiku about AI",
    max_tokens=100,
    temperature=0.9
)

# Clear history
chatbot.clear_history()

# Get conversation history
history = chatbot.get_history()
```


## 🚢 AgentCore Deployment

SimpleChatbot includes full AWS Bedrock AgentCore Runtime integration for production deployment.

### Configuration Status

✅ **Agent Configured**: `agents_mainagent_main_agent`  
✅ **Deployment Type**: Direct Code Deploy (Python 3.13)  
✅ **Memory Resource**: Created and ACTIVE  
✅ **Network Mode**: Public  
⏸️ **Deployment Status**: Pending IAM permissions

### Quick Deploy

```bash
# Install uv package manager (if not installed)
# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install zip utility (Windows)
choco install zip -y

# Run setup script
# Windows
scripts\setup_main_agents.bat

# Linux/macOS
chmod +x scripts/setup_main_agents.sh
./scripts/setup_main_agents.sh

# Deploy to AWS
uvx --from bedrock-agentcore-starter-toolkit agentcore launch

# Check status
uvx --from bedrock-agentcore-starter-toolkit agentcore status

# Invoke agent
uvx --from bedrock-agentcore-starter-toolkit agentcore invoke '{"message": "Hello"}'
```

### AgentCore Features

- **Direct Code Deploy**: No Docker required, Python code deployed directly
- **Auto-scaling**: Automatic scaling based on demand
- **Memory Management**: 30-day short-term memory retention
- **CloudWatch Integration**: Logs and metrics automatically collected
- **IAM Authorization**: Secure identity-based access
- **Observability**: Full tracing and monitoring support

### Deployment Requirements

**IAM Permissions Required:**
- `iam:CreateRole`
- `iam:AttachRolePolicy`
- `iam:PutRolePolicy`
- `iam:GetRole`
- `iam:PassRole`
- `bedrock:*`
- `logs:*`
- `s3:*`

**Alternative**: Pre-create IAM execution role and configure:
```bash
uvx --from bedrock-agentcore-starter-toolkit agentcore configure \
  --execution-role-arn arn:aws:iam::ACCOUNT:role/ROLE_NAME
```

### Local Testing

Test AgentCore integration locally without AWS deployment:

```bash
uvx --from bedrock-agentcore-starter-toolkit agentcore launch --local
```

### Monitoring

```bash
# View agent status
uvx --from bedrock-agentcore-starter-toolkit agentcore status

# Tail CloudWatch logs
aws logs tail /aws/bedrock/agentcore/mainagent --follow

# View memory status
aws bedrock-agent list-memories
```

For detailed deployment instructions, see [docs/deployment.md](docs/deployment.md)


## ⚙️ Configuration

### Available Models

| Model | Model ID | Best For | Speed | Cost |
|-------|----------|----------|-------|------|
| **Claude Sonnet 4.5** (Default) | `us.anthropic.claude-sonnet-4-20250514-v1:0` | Balanced performance | Fast | Medium |
| **Claude Sonnet 4** | `us.anthropic.claude-sonnet-4-20250514-v1:0` | Complex reasoning | Medium | Medium |
| **Claude Haiku 3.5** | `us.anthropic.claude-3-5-haiku-20241022-v1:0` | Quick responses | Fastest | Low |
| **Claude Opus 4** | `us.anthropic.claude-opus-4-20250514-v1:0` | Advanced tasks | Slower | High |

### Environment Variables

Create `.env` file (see `.env.example`):

```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_PROFILE=default

# Model Configuration
DEFAULT_MODEL=sonnet-4.5
MAX_TOKENS=4096
TEMPERATURE=0.7
TOP_P=0.9

# Application Configuration
CONVERSATION_HISTORY_LIMIT=20
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=False
```

### Custom Configuration

Edit `src/simplechatbot/config.py`:

```python
class Config:
    # AWS Configuration
    AWS_REGION = "us-east-1"
    
    # Model Configuration
    DEFAULT_MODEL = "sonnet-4.5"
    MAX_TOKENS = 4096
    TEMPERATURE = 0.7
    
    # System Prompt
    SYSTEM_PROMPT = """You are a helpful AI assistant..."""
    
    # Conversation Settings
    CONVERSATION_HISTORY_LIMIT = 20
```


## 📁 Project Structure

```
SimpleChatbot/
├── README.md                           # This file
├── LICENSE                             # MIT License
├── .gitignore                          # Git ignore patterns
├── .env.example                        # Environment template
├── pyproject.toml                      # Project configuration
├── .bedrock_agentcore.yaml             # AgentCore configuration
│
├── .bedrock_agentcore/                 # AgentCore build artifacts
│   └── agents_mainagent_main_agent/
│
├── agents/                             # AgentCore agents
│   ├── mainagent/                      # Main orchestrator agent
│   │   ├── __init__.py
│   │   ├── main_agent.py               # Strands Agents implementation
│   │   ├── logger.py                   # Structured logging
│   │   ├── errors.py                   # Custom exceptions
│   │   ├── retry.py                    # Retry logic
│   │   ├── models.py                   # Data models
│   │   ├── pyproject.toml              # Agent dependencies
│   │   └── uv.lock                     # Dependency lock file
│   └── searchagent/                    # Web search specialist agent
│       ├── __init__.py
│       ├── search_agent.py             # Search agent implementation
│       ├── tavily_tools.py             # Tavily API integration
│       ├── logger.py                   # Structured logging
│       ├── errors.py                   # Custom exceptions
│       ├── models.py                   # Data models
│       ├── pyproject.toml              # Agent dependencies
│       └── uv.lock                     # Dependency lock file
│
├── scripts/                            # Automation scripts
│   ├── run.bat / run.sh                # CLI launcher
│   ├── run_web.bat / run_web.sh        # Web launcher
│   ├── setup_main_agents.bat / .sh     # AgentCore setup
│   ├── setup_search_agent.bat / .sh    # SearchAgent setup
│   └── set_aws_credentials.*.example   # Credential templates
│
├── src/simplechatbot/                  # Main application
│   ├── __init__.py
│   ├── chatbot.py                      # Core chatbot logic
│   ├── config.py                       # Configuration
│   ├── cli.py                          # CLI interface
│   └── web/                            # Web application
│       ├── __init__.py
│       ├── app.py                      # Flask application
│       ├── static/
│       │   ├── css/style.css           # Styles with web search UI
│       │   ├── js/chat.js              # Frontend logic with search
│       │   └── images/logo.svg         # Logo
│       └── templates/
│           ├── base.html               # Base template
│           └── index.html              # Main page with search toggle
│
├── docs/                               # Documentation
│   ├── setup.md                        # Setup guide
│   ├── api.md                          # API reference
│   ├── deployment.md                   # Deployment guide
│   └── multi-agent-architecture.md     # Architecture documentation
│
└── .kiro/                              # Kiro IDE configuration
    ├── specs/                          # Feature specifications
    │   ├── main-agent/
    │   │   ├── requirements.md
    │   │   ├── design.md
    │   │   └── tasks.md
    │   └── search-agent/
    │       ├── requirements.md
    │       ├── design.md
    │       └── tasks.md
    └── settings/
        └── mcp.json                    # MCP configuration
```


## 🚀 Production Deployment

### AWS EC2

```bash
# Update system
sudo yum update -y
sudo yum install python3 python3-pip git -y

# Clone repository
git clone https://github.com/PranithaVadde/SimpleChatbot-AgentcoreDeployed.git
cd SimpleChatbot-AgentcoreDeployed

# Setup virtual environment
python3 -m venv venv_new
source venv_new/bin/activate
pip install -e .

# Install production server
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 simplechatbot.web.app:app
```

### Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir -e .

EXPOSE 5000

CMD ["python", "-m", "simplechatbot.web.app"]
```

**Build and Run:**
```bash
# Build image
docker build -t simplechatbot:latest .

# Run container
docker run -d -p 5000:5000 \
  -e AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID} \
  -e AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY} \
  -e AWS_REGION=us-east-1 \
  --name simplechatbot \
  simplechatbot:latest
```

### AWS Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize application
eb init -p python-3.11 simplechatbot --region us-east-1

# Create environment
eb create simplechatbot-prod

# Deploy updates
eb deploy

# Open application
eb open
```

### AWS Lambda + API Gateway

See [docs/deployment.md](docs/deployment.md) for serverless deployment guide.

### Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: simplechatbot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: simplechatbot
  template:
    metadata:
      labels:
        app: simplechatbot
    spec:
      containers:
      - name: simplechatbot
        image: simplechatbot:latest
        ports:
        - containerPort: 5000
        env:
        - name: AWS_REGION
          value: "us-east-1"
        - name: AWS_ACCESS_KEY_ID
          valueFrom:
            secretKeyRef:
              name: aws-credentials
              key: access-key-id
        - name: AWS_SECRET_ACCESS_KEY
          valueFrom:
            secretKeyRef:
              name: aws-credentials
              key: secret-access-key
```


## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Setup Guide](docs/setup.md) | Detailed installation and configuration |
| [API Documentation](docs/api.md) | API reference and code examples |
| [Deployment Guide](docs/deployment.md) | Production deployment strategies |
| [Multi-Agent Architecture](docs/multi-agent-architecture.md) | Agent architecture details |

## 🔒 Security

### Best Practices Implemented

- ✅ No hardcoded credentials
- ✅ Environment-based configuration
- ✅ SSL/TLS certificate validation
- ✅ Input sanitization
- ✅ Error message sanitization
- ✅ IAM least-privilege principle
- ✅ Secure credential storage
- ✅ .gitignore for sensitive files

### Security Checklist

- [ ] Rotate AWS credentials regularly
- [ ] Use IAM roles instead of access keys (production)
- [ ] Enable CloudWatch logging
- [ ] Implement rate limiting
- [ ] Use HTTPS in production
- [ ] Regular security audits
- [ ] Monitor AWS costs
- [ ] Review IAM permissions

## 🧪 Testing

### Manual Testing

```bash
# Test CLI
python -m simplechatbot.cli

# Test web interface
python -m simplechatbot.web.app
# Visit http://localhost:5000
```

### Automated Testing

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests (when implemented)
pytest tests/

# Code coverage
pytest --cov=simplechatbot tests/

# Linting
flake8 src/
black --check src/

# Type checking
mypy src/
```

## 🐛 Troubleshooting

### Common Issues

**Issue: SSL Certificate Validation Error**
```
Solution: Ensure certifi package is installed
pip install certifi>=2024.0.0
```

**Issue: AWS Credentials Not Found**
```
Solution: Configure AWS credentials
aws configure
# OR
Set environment variables in scripts/set_aws_credentials.bat
```

**Issue: Model Access Denied**
```
Solution: Request model access in AWS Console
AWS Console → Bedrock → Model access → Request access
```

**Issue: AgentCore Deployment Fails**
```
Solution: Check IAM permissions
Required: iam:CreateRole, iam:AttachRolePolicy
See AGENTCORE_DEPLOYMENT_STATUS.md for details
```

**Issue: Port 5000 Already in Use**
```
Solution: Change port in config.py or use different port
python -m simplechatbot.web.app --port 8000
```


## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

### Development Setup

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/SimpleChatbot-AgentcoreDeployed.git
cd SimpleChatbot-AgentcoreDeployed

# Create virtual environment
python -m venv venv_new
source venv_new/bin/activate  # or venv_new\Scripts\activate on Windows

# Install with dev dependencies
pip install -e ".[dev]"

# Create feature branch
git checkout -b feature/amazing-feature
```

### Code Standards

- Follow PEP 8 style guide
- Add type hints to all functions
- Write docstrings for public APIs
- Include unit tests for new features
- Update documentation as needed

### Pull Request Process

1. Update README.md with details of changes
2. Update RELEASE_NOTES.md with version changes
3. Ensure all tests pass
4. Update documentation
5. Submit pull request with clear description

### Code Review Checklist

- [ ] Code follows PEP 8
- [ ] Type hints added
- [ ] Docstrings present
- [ ] Tests included
- [ ] Documentation updated
- [ ] No hardcoded credentials
- [ ] Error handling implemented

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026 Pranitha Vadde

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```


## 🏷️ Keywords & Tags

`amazon-bedrock` `aws-agentcore` `chatbot` `python` `flask` `aws` `anthropic` `claude` `ai` `machine-learning` `conversational-ai` `llm` `boto3` `strands-agents` `web-application` `cli` `production-ready` `enterprise` `agentcore-runtime` `bedrock-runtime`

## 🙏 Acknowledgments

- **Amazon Web Services** - For Amazon Bedrock and AgentCore services
- **Anthropic** - For Claude AI models
- **AWS Labs** - For bedrock-agentcore-starter-toolkit
- **Strands Agents** - For agent framework
- **Python Community** - For excellent libraries and tools

## 📞 Support & Contact

### Get Help

- **Issues**: [GitHub Issues](https://github.com/PranithaVadde/SimpleChatbot-AgentcoreDeployed/issues)
- **Discussions**: [GitHub Discussions](https://github.com/PranithaVadde/SimpleChatbot-AgentcoreDeployed/discussions)
- **Documentation**: See [docs/](docs/) directory

### Reporting Bugs

When reporting bugs, please include:
- Python version
- Operating system
- Error messages and stack traces
- Steps to reproduce
- Expected vs actual behavior

### Feature Requests

Feature requests are welcome! Please:
- Check existing issues first
- Provide clear use case
- Explain expected behavior
- Consider implementation complexity

## 📊 Project Status

![GitHub last commit](https://img.shields.io/github/last-commit/PranithaVadde/SimpleChatbot-AgentcoreDeployed)
![GitHub issues](https://img.shields.io/github/issues/PranithaVadde/SimpleChatbot-AgentcoreDeployed)
![GitHub stars](https://img.shields.io/github/stars/PranithaVadde/SimpleChatbot-AgentcoreDeployed)
![GitHub forks](https://img.shields.io/github/forks/PranithaVadde/SimpleChatbot-AgentcoreDeployed)
![GitHub license](https://img.shields.io/github/license/PranithaVadde/SimpleChatbot-AgentcoreDeployed)

### Current Status

| Component | Status | Notes |
|-----------|--------|-------|
| Web Interface | ✅ Production Ready | Fully functional |
| CLI Interface | ✅ Production Ready | Fully functional |
| AgentCore Integration | ✅ Configured | Pending IAM permissions |
| Documentation | ✅ Complete | Comprehensive guides |
| Security | ✅ Hardened | No credentials in code |
| Testing | ⚠️ Manual | Automated tests pending |
| CI/CD | ⏳ Planned | GitHub Actions planned |

### Roadmap

- [x] Core chatbot functionality
- [x] Web and CLI interfaces
- [x] Multi-agent architecture with SearchAgent
- [x] Web search with Tavily API integration
- [x] AgentCore integration
- [x] Production documentation
- [x] Security hardening
- [ ] Automated testing suite
- [ ] CI/CD pipeline
- [ ] Performance optimization
- [ ] Multi-language support
- [ ] Advanced memory management

## 🌟 Star History

If you find this project useful, please consider giving it a star! ⭐

## 📈 Version History

See release history in the GitHub releases page.

**Current Version**: 1.0.0  
**Release Date**: February 2026  
**Status**: Production Ready

---

<div align="center">

**Built with ❤️ using Amazon Bedrock, AgentCore, and Python**

Made by [Pranitha Vadde](https://github.com/PranithaVadde)

[⬆ Back to Top](#-simplechatbot-with-agentcore-deployment)

</div>
