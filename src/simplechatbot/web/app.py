"""
Flask web application for SimpleChatbot.

This module provides the web interface for interacting with the chatbot.
"""

import os
from flask import Flask, render_template, request, jsonify, session
from typing import Dict, Any
import secrets

# Import from parent package
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from simplechatbot.chatbot import SimpleChatbot
from simplechatbot.config import Config

# Initialize Flask app
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# Disable caching in development
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
if app.config.get('ENV') == 'development':
    app.config['TEMPLATES_AUTO_RELOAD'] = True

# Store chatbot instances per session
chatbots: Dict[str, SimpleChatbot] = {}


def get_chatbot() -> SimpleChatbot:
    """
    Get or create a chatbot instance for the current session.

    Returns:
        SimpleChatbot instance for this session
    """
    session_id = session.get("session_id")
    if not session_id:
        session_id = secrets.token_hex(16)
        session["session_id"] = session_id

    if session_id not in chatbots:
        chatbots[session_id] = SimpleChatbot()

    return chatbots[session_id]


@app.route("/")
def index() -> str:
    """
    Render the main chat interface.

    Returns:
        Rendered HTML template
    """
    models = Config.list_available_models()
    default_model = Config.DEFAULT_MODEL
    return render_template("index.html", models=models, default_model=default_model)


@app.route("/test")
def test_page() -> str:
    """
    Render test page to verify features.

    Returns:
        Rendered test template
    """
    return render_template("test.html")


@app.route("/api/chat", methods=["POST"])
def chat() -> Any:
    """
    Handle chat messages from the user.

    Expected JSON payload:
        {
            "message": "user message text",
            "model": "model-key" (optional),
            "web_search": true/false (optional)
        }

    Returns:
        JSON response with chatbot reply or error
    """
    try:
        data = request.get_json()

        if not data or "message" not in data:
            return jsonify({"error": "No message provided"}), 400

        user_message = data["message"].strip()
        if not user_message:
            return jsonify({"error": "Empty message"}), 400

        # Get or create chatbot for this session
        chatbot = get_chatbot()

        # Update model if specified
        if "model" in data:
            model_key = data["model"]
            try:
                chatbot.set_model(model_key)
            except ValueError as e:
                return jsonify({"error": str(e)}), 400

        # Check if web search is enabled
        web_search_enabled = data.get("web_search", False)
        
        # Get response from chatbot
        # Note: web_search parameter will be used when SearchAgent integration is complete
        response = chatbot.get_response(user_message)
        
        # Prepare response with metadata
        response_data = {
            "response": response,
            "model": chatbot.model_key,
            "model_name": Config.get_model_name(chatbot.model_key),
            "metadata": {
                "web_search_enabled": web_search_enabled,
                "sources": []  # Will be populated when SearchAgent is integrated
            }
        }

        return jsonify(response_data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/clear", methods=["POST"])
def clear_history() -> Any:
    """
    Clear the conversation history for the current session.

    Returns:
        JSON response confirming history was cleared
    """
    try:
        chatbot = get_chatbot()
        chatbot.clear_history()
        return jsonify({"message": "History cleared successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/models", methods=["GET"])
def get_models() -> Any:
    """
    Get list of available models.

    Returns:
        JSON response with available models
    """
    try:
        models = Config.list_available_models()
        return jsonify({"models": models})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health() -> Any:
    """
    Health check endpoint.

    Returns:
        JSON response indicating service health
    """
    return jsonify({"status": "healthy", "service": "SimpleChatbot"})


def main() -> None:
    """Main entry point for the web application."""
    print(f"Starting SimpleChatbot Web GUI on http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    print("Press Ctrl+C to stop the server")
    app.run(
        host=Config.FLASK_HOST,
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG
    )


if __name__ == "__main__":
    main()
