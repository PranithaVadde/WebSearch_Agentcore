"""
Core chatbot module for SimpleChatbot.

This module contains the SimpleChatbot class which handles interactions
with Amazon Bedrock Anthropic Claude models using the Converse API.
"""

import os
import boto3
from typing import List, Dict, Any, Optional
from botocore.exceptions import ClientError
from .config import Config


class SimpleChatbot:
    """
    SimpleChatbot class for interacting with Amazon Bedrock Anthropic Claude models.

    This class provides methods to send messages to Claude models and maintain
    conversation history using the Bedrock Converse API.
    """

    def __init__(self, model_key: str = None, region: str = None):
        """
        Initialize the SimpleChatbot.

        Args:
            model_key: Model key to use (e.g., 'sonnet-4.5'). Defaults to Config.DEFAULT_MODEL
            region: AWS region. Defaults to Config.AWS_REGION
        """
        self.model_key = model_key or Config.DEFAULT_MODEL
        self.region = region or Config.AWS_REGION
        self.model_id = Config.get_model_id(self.model_key)

        # Initialize Bedrock Runtime client
        # boto3 will automatically use credentials in this order:
        # 1. Environment variables (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN)
        # 2. AWS CLI credentials (~/.aws/credentials)
        # 3. IAM role (for EC2/ECS/Lambda)
        import os
        
        # Only explicitly set credentials if ALL required env vars are present
        # This allows boto3 to fall back to AWS CLI credentials if env vars are missing/expired
        has_env_creds = (
            os.getenv("AWS_ACCESS_KEY_ID") and 
            os.getenv("AWS_SECRET_ACCESS_KEY")
        )
        
        session_kwargs = {"region_name": self.region}
        
        if has_env_creds:
            # Use environment variables if present
            session_kwargs["aws_access_key_id"] = os.getenv("AWS_ACCESS_KEY_ID")
            session_kwargs["aws_secret_access_key"] = os.getenv("AWS_SECRET_ACCESS_KEY")
            if os.getenv("AWS_SESSION_TOKEN"):
                session_kwargs["aws_session_token"] = os.getenv("AWS_SESSION_TOKEN")
        # Otherwise, boto3 will use AWS CLI credentials automatically
        
        session = boto3.Session(**session_kwargs)
        
        # Configure client with SSL certificate handling for Windows Python 3.14+
        # Set SSL_CERT_FILE environment variable for boto3
        try:
            import certifi
            cert_path = certifi.where()
            os.environ['SSL_CERT_FILE'] = cert_path
            os.environ['REQUESTS_CA_BUNDLE'] = cert_path
            verify_setting = cert_path
        except Exception as e:
            # Fallback: disable SSL verification if certifi fails
            # WARNING: Not recommended for production
            import warnings
            warnings.warn(f"SSL certificate verification disabled due to: {e}")
            verify_setting = False
        
        self.client = session.client(
            service_name="bedrock-runtime",
            verify=verify_setting
        )

        # Conversation history
        self.messages: List[Dict[str, Any]] = []

    def get_response(
        self,
        user_message: str,
        max_tokens: int = None,
        temperature: float = None,
    ) -> str:
        """
        Get a response from the chatbot for a given user message.

        Args:
            user_message: The user's input message
            max_tokens: Maximum tokens in response. Defaults to Config.MAX_TOKENS
            temperature: Temperature for response generation. Defaults to Config.TEMPERATURE

        Returns:
            The chatbot's response text

        Raises:
            ClientError: If there's an error calling the Bedrock API
            Exception: For other unexpected errors
        """
        # Add user message to conversation history
        self.messages.append({
            "role": "user",
            "content": [{"text": user_message}]
        })

        # Limit conversation history
        if len(self.messages) > Config.CONVERSATION_HISTORY_LIMIT:
            self.messages = self.messages[-Config.CONVERSATION_HISTORY_LIMIT:]

        # Prepare inference configuration
        inference_config = {
            "maxTokens": max_tokens or Config.MAX_TOKENS,
            "temperature": temperature or Config.TEMPERATURE,
            "topP": Config.TOP_P,
        }

        try:
            # Call Bedrock Converse API
            response = self.client.converse(
                modelId=self.model_id,
                messages=self.messages,
                system=[{"text": Config.SYSTEM_PROMPT}],
                inferenceConfig=inference_config,
            )

            # Extract assistant message
            assistant_message = response["output"]["message"]
            self.messages.append(assistant_message)

            # Extract and return text response
            response_text = assistant_message["content"][0]["text"]
            return response_text

        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "Unknown")
            error_message = e.response.get("Error", {}).get("Message", str(e))
            raise Exception(
                f"AWS Bedrock API Error ({error_code}): {error_message}"
            ) from e
        except KeyError as e:
            raise Exception(
                f"Unexpected response format from Bedrock API: {str(e)}"
            ) from e
        except Exception as e:
            raise Exception(f"Error getting response from chatbot: {str(e)}") from e

    def clear_history(self) -> None:
        """Clear the conversation history."""
        self.messages = []

    def get_history(self) -> List[Dict[str, Any]]:
        """
        Get the current conversation history.

        Returns:
            List of message dictionaries
        """
        return self.messages.copy()

    def set_model(self, model_key: str) -> None:
        """
        Change the model being used.

        Args:
            model_key: New model key to use

        Raises:
            ValueError: If model key is invalid
        """
        self.model_key = model_key
        self.model_id = Config.get_model_id(model_key)

    def chat_loop(self) -> None:
        """
        Run an interactive chat loop in the CLI.

        This method is useful for testing the chatbot in a terminal.
        Type 'quit', 'exit', or 'bye' to exit the loop.
        """
        from rich.console import Console
        from rich.markdown import Markdown
        from rich.panel import Panel

        console = Console()

        console.print(
            Panel.fit(
                "[bold cyan]SimpleChatbot[/bold cyan]\n"
                f"Model: {Config.get_model_name(self.model_key)}\n"
                "Type 'quit', 'exit', or 'bye' to exit",
                border_style="cyan"
            )
        )

        while True:
            try:
                # Get user input
                user_input = console.input("\n[bold green]You:[/bold green] ")

                # Check for exit commands
                if user_input.lower() in ["quit", "exit", "bye"]:
                    console.print("\n[yellow]Goodbye![/yellow]")
                    break

                # Skip empty input
                if not user_input.strip():
                    continue

                # Show loading indicator
                with console.status("[bold cyan]Thinking...", spinner="dots"):
                    response = self.get_response(user_input)

                # Display response
                console.print("\n[bold blue]Assistant:[/bold blue]")
                console.print(Markdown(response))

            except KeyboardInterrupt:
                console.print("\n\n[yellow]Goodbye![/yellow]")
                break
            except Exception as e:
                console.print(f"\n[bold red]Error:[/bold red] {str(e)}")


if __name__ == "__main__":
    # Allow running this module directly for CLI testing
    chatbot = SimpleChatbot()
    chatbot.chat_loop()
