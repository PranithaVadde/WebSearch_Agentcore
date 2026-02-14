@echo off
REM Setup script for SearchAgent deployment using AgentCore CLI (Windows)
REM This script configures the SearchAgent for deployment to AWS Bedrock AgentCore Runtime
REM
REM Usage: setup_search_agent.bat
REM

setlocal enabledelayedexpansion

echo ==========================================
echo   SearchAgent Setup for AgentCore Runtime
echo ==========================================
echo.

REM Function to validate prerequisites
call :validate_prerequisites
if errorlevel 1 goto :error
echo.

REM Function to install AgentCore CLI
call :install_agentcore_cli
if errorlevel 1 goto :error
echo.

REM Function to configure agent
call :configure_agent
if errorlevel 1 goto :error
echo.

REM Function to launch agent
call :launch_agent
if errorlevel 1 goto :error
echo.

REM Function to output configuration
call :output_configuration
goto :end

:validate_prerequisites
    echo [INFO] Validating prerequisites...
    
    REM Check for AWS CLI
    where aws >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] AWS CLI is not installed
        echo   Install from: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html
        exit /b 1
    ) else (
        echo [OK] AWS CLI is installed
    )
    
    REM Check for uv
    where uv >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] uv package manager is not installed
        echo   Install from: https://docs.astral.sh/uv/getting-started/installation/
        exit /b 1
    ) else (
        echo [OK] uv is installed
    )
    
    REM Check AWS credentials
    aws sts get-caller-identity >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] AWS credentials are not configured or invalid
        echo   Run: aws configure
        exit /b 1
    ) else (
        echo [OK] AWS credentials are configured
    )
    
    REM Check TAVILY_API_KEY environment variable
    if "%TAVILY_API_KEY%"=="" (
        echo [ERROR] TAVILY_API_KEY environment variable is not set
        echo   Set it with: set TAVILY_API_KEY=your_api_key
        exit /b 1
    ) else (
        echo [OK] TAVILY_API_KEY is set
    )
    
    echo [OK] All prerequisites validated
    exit /b 0

:install_agentcore_cli
    echo [INFO] Checking AgentCore CLI installation...
    
    REM Check if agentcore command exists via uvx
    uvx --from bedrock-agentcore-starter-toolkit agentcore --help >nul 2>&1
    if errorlevel 1 (
        echo [INFO] Installing AgentCore CLI...
        uvx bedrock-agentcore-starter-toolkit --help >nul 2>&1
        if errorlevel 1 (
            echo [ERROR] Failed to install AgentCore CLI
            exit /b 1
        ) else (
            echo [OK] AgentCore CLI installed successfully
        )
    ) else (
        echo [OK] AgentCore CLI is already installed
    )
    exit /b 0

:configure_agent
    echo [INFO] Configuring SearchAgent with AgentCore CLI...
    
    REM Run agentcore configure with deployment parameters
    uvx --from bedrock-agentcore-starter-toolkit agentcore configure --entrypoint agents/searchagent/search_agent.py --deployment-type direct_code_deploy --runtime PYTHON_3_13 --non-interactive
    
    if errorlevel 1 (
        echo [ERROR] SearchAgent configuration failed
        exit /b 1
    ) else (
        echo [OK] SearchAgent configured successfully
    )
    exit /b 0

:launch_agent
    echo [INFO] Launching SearchAgent to AWS...
    
    REM Run agentcore launch with TAVILY_API_KEY environment variable
    uvx --from bedrock-agentcore-starter-toolkit agentcore launch --env TAVILY_API_KEY=%TAVILY_API_KEY%
    
    if errorlevel 1 (
        echo [ERROR] SearchAgent launch failed
        exit /b 1
    ) else (
        echo [OK] SearchAgent launched successfully
    )
    exit /b 0

:output_configuration
    echo.
    echo [OK] SearchAgent deployment complete!
    echo.
    echo [INFO] Retrieving SearchAgent information...
    
    REM Get agent status to retrieve ARN and runtime URL
    uvx --from bedrock-agentcore-starter-toolkit agentcore status > temp_status.txt 2>&1
    
    echo.
    echo SearchAgent Details:
    findstr /i "ARN" temp_status.txt 2>nul
    findstr /i "runtime url endpoint" temp_status.txt 2>nul
    del temp_status.txt 2>nul
    
    echo.
    echo [INFO] Next steps for Mainagent integration:
    echo.
    echo 1. Copy the SearchAgent runtime URL from above
    echo.
    echo 2. Set the SEARCHAGENT_URL environment variable:
    echo    set SEARCHAGENT_URL=^<runtime_url_from_above^>
    echo.
    echo 3. Update and redeploy the Mainagent with the SearchAgent URL:
    echo    cd agents\mainagent
    echo    uvx --from bedrock-agentcore-starter-toolkit agentcore launch --env SEARCHAGENT_URL=%%SEARCHAGENT_URL%%
    echo.
    echo 4. Grant IAM permissions for Mainagent to invoke SearchAgent:
    echo    See docs\deployment.md for IAM policy configuration
    echo.
    echo 5. Test the integration:
    echo    Ask the chatbot: 'What are the latest AI developments?'
    echo.
    echo [INFO] For more information, see agents\searchagent\README.md
    exit /b 0

:error
    echo.
    echo [ERROR] Setup failed. Please check the error messages above.
    exit /b 1

:end
    endlocal
    exit /b 0
