#!/bin/bash
#
# Setup script for SearchAgent deployment using AgentCore CLI
# This script configures the SearchAgent for deployment to AWS Bedrock AgentCore Runtime
#
# Usage: ./setup_search_agent.sh
#

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to validate prerequisites
validate_prerequisites() {
    print_info "Validating prerequisites..."
    
    local all_valid=true
    
    # Check for AWS CLI
    if ! command_exists aws; then
        print_error "AWS CLI is not installed"
        echo "  Install from: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
        all_valid=false
    else
        print_success "AWS CLI is installed"
    fi
    
    # Check for uv
    if ! command_exists uv; then
        print_error "uv package manager is not installed"
        echo "  Install from: https://docs.astral.sh/uv/getting-started/installation/"
        all_valid=false
    else
        print_success "uv is installed"
    fi
    
    # Check AWS credentials
    if ! aws sts get-caller-identity >/dev/null 2>&1; then
        print_error "AWS credentials are not configured or invalid"
        echo "  Run: aws configure"
        all_valid=false
    else
        print_success "AWS credentials are configured"
    fi
    
    # Check TAVILY_API_KEY environment variable
    if [ -z "$TAVILY_API_KEY" ]; then
        print_error "TAVILY_API_KEY environment variable is not set"
        echo "  Set it with: export TAVILY_API_KEY=your_api_key"
        all_valid=false
    else
        print_success "TAVILY_API_KEY is set"
    fi
    
    if [ "$all_valid" = false ]; then
        print_error "Prerequisites validation failed. Please install missing components."
        exit 1
    fi
    
    print_success "All prerequisites validated"
}

# Function to install AgentCore CLI
install_agentcore_cli() {
    print_info "Checking AgentCore CLI installation..."
    
    # Test if agentcore is accessible via uvx
    if ! uvx --from bedrock-agentcore-starter-toolkit agentcore --help >/dev/null 2>&1; then
        print_info "Installing AgentCore CLI..."
        uvx bedrock-agentcore-starter-toolkit --help >/dev/null 2>&1
        
        if [ $? -eq 0 ]; then
            print_success "AgentCore CLI installed successfully"
        else
            print_error "Failed to install AgentCore CLI"
            exit 1
        fi
    else
        print_success "AgentCore CLI is already installed"
    fi
}

# Function to configure agent
configure_agent() {
    print_info "Configuring SearchAgent with AgentCore CLI..."
    
    # Run agentcore configure with A2A protocol parameters
    uvx --from bedrock-agentcore-starter-toolkit agentcore configure \
        --entrypoint agents/searchagent/search_agent.py \
        --deployment-type direct_code_deploy \
        --runtime PYTHON_3_13 \
        --non-interactive
    
    if [ $? -eq 0 ]; then
        print_success "SearchAgent configured successfully"
    else
        print_error "SearchAgent configuration failed"
        exit 1
    fi
}

# Function to launch agent
launch_agent() {
    print_info "Launching SearchAgent to AWS..."
    
    # Run agentcore launch with TAVILY_API_KEY environment variable
    uvx --from bedrock-agentcore-starter-toolkit agentcore launch \
        --env TAVILY_API_KEY="$TAVILY_API_KEY"
    
    if [ $? -eq 0 ]; then
        print_success "SearchAgent launched successfully"
    else
        print_error "SearchAgent launch failed"
        exit 1
    fi
}

# Function to output configuration
output_configuration() {
    echo ""
    print_success "SearchAgent deployment complete!"
    echo ""
    print_info "Retrieving SearchAgent information..."
    
    # Get agent status to retrieve ARN and runtime URL
    STATUS_OUTPUT=$(uvx --from bedrock-agentcore-starter-toolkit agentcore status 2>&1)
    
    # Extract ARN and runtime URL from status output
    ARN=$(echo "$STATUS_OUTPUT" | grep -i "ARN" | head -1 || echo "Check agentcore status for ARN")
    RUNTIME_URL=$(echo "$STATUS_OUTPUT" | grep -i "runtime.*url\|endpoint" | head -1 || echo "Check agentcore status for runtime URL")
    
    echo ""
    echo "SearchAgent Details:"
    echo "  $ARN"
    echo "  $RUNTIME_URL"
    echo ""
    print_info "Next steps for Mainagent integration:"
    echo ""
    echo "1. Copy the SearchAgent runtime URL from above"
    echo ""
    echo "2. Set the SEARCHAGENT_URL environment variable:"
    echo "   export SEARCHAGENT_URL=<runtime_url_from_above>"
    echo ""
    echo "3. Update and redeploy the Mainagent with the SearchAgent URL:"
    echo "   cd agents/mainagent"
    echo "   uvx --from bedrock-agentcore-starter-toolkit agentcore launch --env SEARCHAGENT_URL=\$SEARCHAGENT_URL"
    echo ""
    echo "4. Grant IAM permissions for Mainagent to invoke SearchAgent:"
    echo "   See docs/deployment.md for IAM policy configuration"
    echo ""
    echo "5. Test the integration:"
    echo "   Ask the chatbot: 'What are the latest AI developments?'"
    echo ""
    print_info "For more information, see agents/searchagent/README.md"
}

# Main execution
main() {
    echo "=========================================="
    echo "  SearchAgent Setup for AgentCore Runtime"
    echo "=========================================="
    echo ""
    
    validate_prerequisites
    echo ""
    
    install_agentcore_cli
    echo ""
    
    configure_agent
    echo ""
    
    launch_agent
    echo ""
    
    output_configuration
}

# Run main function
main
