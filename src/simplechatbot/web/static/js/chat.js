// SimpleChatbot JavaScript

class ChatApp {
    constructor() {
        this.chatMessages = document.getElementById('chat-messages');
        this.userInput = document.getElementById('user-input');
        this.sendButton = document.getElementById('send-button');
        this.clearButton = document.getElementById('clear-button');
        this.modelSelect = document.getElementById('model-select');
        this.webSearchToggle = document.getElementById('web-search-toggle');
        this.searchIndicator = document.getElementById('search-indicator');
        
        this.isLoading = false;
        
        // Load saved toggle state from sessionStorage
        const savedToggleState = sessionStorage.getItem('webSearchEnabled');
        if (savedToggleState !== null) {
            this.webSearchToggle.checked = savedToggleState === 'true';
        }
        
        this.init();
    }
    
    init() {
        // Event listeners
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.clearButton.addEventListener('click', () => this.clearConversation());
        
        // Web search toggle - save state to sessionStorage
        this.webSearchToggle.addEventListener('change', () => {
            sessionStorage.setItem('webSearchEnabled', this.webSearchToggle.checked);
        });
        
        this.userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Auto-resize textarea
        this.userInput.addEventListener('input', () => {
            this.userInput.style.height = 'auto';
            this.userInput.style.height = this.userInput.scrollHeight + 'px';
        });
        
        // Focus input on load
        this.userInput.focus();
    }
    
    async sendMessage() {
        const message = this.userInput.value.trim();
        
        if (!message || this.isLoading) {
            return;
        }
        
        // Clear input and reset height
        this.userInput.value = '';
        this.userInput.style.height = 'auto';
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        // Show search indicator if web search is enabled
        const webSearchEnabled = this.webSearchToggle.checked;
        if (webSearchEnabled) {
            this.searchIndicator.style.display = 'flex';
        }
        
        // Show loading indicator
        const loadingId = this.showLoading();
        
        // Disable input while loading
        this.setLoading(true);
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    model: this.modelSelect.value,
                    web_search: webSearchEnabled
                }),
            });
            
            const data = await response.json();
            
            // Hide search indicator
            this.searchIndicator.style.display = 'none';
            
            // Remove loading indicator
            this.removeLoading(loadingId);
            
            if (response.ok) {
                // Add assistant response with sources
                const sources = data.metadata?.sources || [];
                this.addMessage(data.response, 'assistant', sources);
            } else {
                // Show error
                this.showError(data.error || 'An error occurred');
            }
        } catch (error) {
            this.searchIndicator.style.display = 'none';
            this.removeLoading(loadingId);
            this.showError('Network error: ' + error.message);
        } finally {
            this.setLoading(false);
            this.userInput.focus();
        }
    }
    
    addMessage(text, role, sources = []) {
        // Remove welcome message if it exists
        const welcomeMessage = this.chatMessages.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}-message`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = role === 'user' ? 'U' : 'AI';
        
        const content = document.createElement('div');
        content.className = 'message-content';
        
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        
        // Simple markdown-like formatting
        const formattedText = this.formatText(text);
        textDiv.innerHTML = formattedText;
        
        content.appendChild(textDiv);
        
        // Add sources if present (only for assistant messages)
        if (role === 'assistant' && sources && sources.length > 0) {
            const sourcesSection = this.renderSources(sources);
            content.appendChild(sourcesSection);
        }
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatText(text) {
        // Basic formatting: convert newlines to <br>, handle code blocks
        let formatted = text
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');
        
        // Code blocks (```code```)
        formatted = formatted.replace(/```([^`]+)```/g, '<pre><code>$1</code></pre>');
        
        // Inline code (`code`)
        formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');
        
        // Bold (**text**)
        formatted = formatted.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        
        // Italic (*text*)
        formatted = formatted.replace(/\*([^*]+)\*/g, '<em>$1</em>');
        
        // Line breaks
        formatted = formatted.replace(/\n/g, '<br>');
        
        return formatted;
    }
    
    renderSources(sources) {
        // Create collapsible sources section
        const sourcesContainer = document.createElement('div');
        sourcesContainer.className = 'sources-container';
        
        const sourcesHeader = document.createElement('div');
        sourcesHeader.className = 'sources-header';
        sourcesHeader.innerHTML = `
            <span class="sources-title">Sources (${sources.length})</span>
            <span class="sources-toggle">▼</span>
        `;
        
        const sourcesContent = document.createElement('div');
        sourcesContent.className = 'sources-content';
        
        // Render source badges
        sources.forEach((source, index) => {
            const badge = this.createSourceBadge(source, index + 1);
            sourcesContent.appendChild(badge);
        });
        
        // Toggle functionality
        sourcesHeader.addEventListener('click', () => {
            sourcesContent.classList.toggle('collapsed');
            const toggle = sourcesHeader.querySelector('.sources-toggle');
            toggle.textContent = sourcesContent.classList.contains('collapsed') ? '▶' : '▼';
        });
        
        sourcesContainer.appendChild(sourcesHeader);
        sourcesContainer.appendChild(sourcesContent);
        
        return sourcesContainer;
    }
    
    createSourceBadge(source, index) {
        const badge = document.createElement('a');
        badge.className = 'source-badge';
        badge.href = source.url;
        badge.target = '_blank';
        badge.rel = 'noopener noreferrer';
        
        const badgeNumber = document.createElement('span');
        badgeNumber.className = 'source-badge-number';
        badgeNumber.textContent = index;
        
        const badgeContent = document.createElement('div');
        badgeContent.className = 'source-badge-content';
        
        const badgeTitle = document.createElement('div');
        badgeTitle.className = 'source-badge-title';
        badgeTitle.textContent = source.title || 'Untitled';
        
        const badgeSnippet = document.createElement('div');
        badgeSnippet.className = 'source-badge-snippet';
        badgeSnippet.textContent = source.snippet || '';
        
        badgeContent.appendChild(badgeTitle);
        if (source.snippet) {
            badgeContent.appendChild(badgeSnippet);
        }
        
        badge.appendChild(badgeNumber);
        badge.appendChild(badgeContent);
        
        return badge;
    }
    
    showLoading() {
        const loadingDiv = document.createElement('div');
        const loadingId = 'loading-' + Date.now();
        loadingDiv.id = loadingId;
        loadingDiv.className = 'message assistant-message';
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = 'AI';
        
        const content = document.createElement('div');
        content.className = 'message-content';
        
        const indicator = document.createElement('div');
        indicator.className = 'loading-indicator';
        indicator.innerHTML = '<div class="loading-dot"></div><div class="loading-dot"></div><div class="loading-dot"></div>';
        
        content.appendChild(indicator);
        loadingDiv.appendChild(avatar);
        loadingDiv.appendChild(content);
        
        this.chatMessages.appendChild(loadingDiv);
        this.scrollToBottom();
        
        return loadingId;
    }
    
    removeLoading(loadingId) {
        const loadingDiv = document.getElementById(loadingId);
        if (loadingDiv) {
            loadingDiv.remove();
        }
    }
    
    showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.textContent = 'Error: ' + message;
        
        this.chatMessages.appendChild(errorDiv);
        this.scrollToBottom();
        
        // Auto-remove error after 5 seconds
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }
    
    async clearConversation() {
        if (!confirm('Are you sure you want to clear the conversation?')) {
            return;
        }
        
        try {
            const response = await fetch('/api/clear', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
            });
            
            if (response.ok) {
                // Clear messages
                this.chatMessages.innerHTML = `
                    <div class="welcome-message">
                        <h2>Welcome to SimpleChatbot! 👋</h2>
                        <p>I'm an AI assistant powered by Amazon Bedrock and Anthropic Claude models.</p>
                        <p>Ask me anything, and I'll do my best to help you!</p>
                        <div class="workshop-badge">
                            <span class="badge-icon">🔨</span>
                            <span>Build the Builder Workshop</span>
                        </div>
                    </div>
                `;
            } else {
                const data = await response.json();
                this.showError(data.error || 'Failed to clear conversation');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        }
    }
    
    setLoading(loading) {
        this.isLoading = loading;
        this.sendButton.disabled = loading;
        this.userInput.disabled = loading;
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});
