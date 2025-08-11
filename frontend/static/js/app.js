// AI Chatbot Builder - Frontend JavaScript
class ChatbotBuilder {
    constructor() {
        this.currentTab = 'dashboard';
        this.chatbots = [];
        this.templates = [];
        this.functions = [];
        this.currentChatbot = null;
        this.currentConversation = null;
        
        this.init();
    }

    async init() {
        this.setupEventListeners();
        this.setupTemperatureSlider();
        await this.loadInitialData();
        this.switchTab('dashboard');
    }

    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tab = e.currentTarget.dataset.tab;
                this.switchTab(tab);
            });
        });

        // Chatbot form
        const form = document.getElementById('chatbot-form');
        if (form) {
            form.addEventListener('submit', (e) => this.handleCreateChatbot(e));
        }

        // Function toggles
        const functionsCheckbox = document.getElementById('bot-functions');
        if (functionsCheckbox) {
            functionsCheckbox.addEventListener('change', (e) => {
                this.toggleFunctionSelection(e.target.checked);
            });
        }

        // Chat functionality
        const chatInput = document.getElementById('chat-input');
        const sendBtn = document.getElementById('send-btn');
        const botSelect = document.getElementById('chat-bot-select');

        if (chatInput) {
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                }
            });
        }

        if (sendBtn) {
            sendBtn.addEventListener('click', () => this.sendMessage());
        }

        if (botSelect) {
            botSelect.addEventListener('change', (e) => {
                this.selectChatbot(e.target.value);
            });
        }
    }

    setupTemperatureSlider() {
        const slider = document.getElementById('bot-temperature');
        const valueDisplay = document.querySelector('.range-value');
        
        if (slider && valueDisplay) {
            slider.addEventListener('input', (e) => {
                valueDisplay.textContent = e.target.value;
            });
        }
    }

    async loadInitialData() {
        await Promise.all([
            this.loadChatbots(),
            this.loadTemplates(),
            this.loadFunctions()
        ]);
    }

    switchTab(tabName) {
        // Update navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(tabName).classList.add('active');

        this.currentTab = tabName;

        // Load data if needed
        if (tabName === 'dashboard') {
            this.renderChatbots();
        } else if (tabName === 'templates') {
            this.renderTemplates();
        } else if (tabName === 'chat') {
            this.updateChatBotSelector();
        }
    }

    // API Methods
    async apiCall(endpoint, options = {}) {
        try {
            const response = await fetch(endpoint, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API call failed:', error);
            this.showNotification(`API error: ${error.message}`, 'error');
            throw error;
        }
    }

    async loadChatbots() {
        try {
            this.chatbots = await this.apiCall('/api/chatbots');
        } catch (error) {
            this.chatbots = [];
        }
    }

    async loadTemplates() {
        try {
            this.templates = await this.apiCall('/api/templates');
        } catch (error) {
            this.templates = [];
        }
    }

    async loadFunctions() {
        try {
            this.functions = await this.apiCall('/api/functions');
            this.renderFunctionGrid();
        } catch (error) {
            this.functions = [];
        }
    }

    // Chatbot Management
    async handleCreateChatbot(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const config = {
            name: formData.get('name'),
            description: formData.get('description'),
            personality: formData.get('personality'),
            model: formData.get('model'),
            temperature: parseFloat(formData.get('temperature')),
            max_tokens: 1000,
            system_prompt: formData.get('system_prompt'),
            functions_enabled: formData.has('functions_enabled'),
            available_functions: this.getSelectedFunctions()
        };

        try {
            this.showLoading(true);
            const result = await this.apiCall('/api/chatbots', {
                method: 'POST',
                body: JSON.stringify(config)
            });

            this.showNotification(`Chatbot "${config.name}" created successfully!`, 'success');
            await this.loadChatbots();
            this.resetForm();
            this.switchTab('dashboard');
        } catch (error) {
            this.showNotification('Failed to create chatbot', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    async deleteChatbot(chatbotId) {
        if (!confirm('Are you sure you want to delete this chatbot?')) {
            return;
        }

        try {
            await this.apiCall(`/api/chatbots/${chatbotId}`, {
                method: 'DELETE'
            });

            this.showNotification('Chatbot deleted successfully', 'success');
            await this.loadChatbots();
            this.renderChatbots();
        } catch (error) {
            this.showNotification('Failed to delete chatbot', 'error');
        }
    }

    async createFromTemplate(templateId) {
        const name = prompt('Enter a name for your new chatbot:');
        if (!name) return;

        try {
            this.showLoading(true);
            const result = await this.apiCall(`/api/templates/${templateId}/create`, {
                method: 'POST',
                body: JSON.stringify({ name })
            });

            this.showNotification(`Chatbot "${name}" created from template!`, 'success');
            await this.loadChatbots();
            this.switchTab('dashboard');
        } catch (error) {
            this.showNotification('Failed to create chatbot from template', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    // Chat Functionality
    selectChatbot(chatbotId) {
        if (!chatbotId) {
            this.currentChatbot = null;
            this.currentConversation = null;
            document.getElementById('chat-input').disabled = true;
            document.getElementById('send-btn').disabled = true;
            this.clearChatMessages();
            return;
        }

        this.currentChatbot = chatbotId;
        this.currentConversation = null;
        document.getElementById('chat-input').disabled = false;
        document.getElementById('send-btn').disabled = false;
        this.clearChatMessages();
        
        // Add welcome message
        const bot = this.chatbots.find(b => b.id === chatbotId);
        if (bot) {
            this.addMessageToChat('assistant', `Hello! I'm ${bot.name}. ${bot.description} How can I help you today?`);
        }
    }

    async sendMessage() {
        const input = document.getElementById('chat-input');
        const message = input.value.trim();
        
        if (!message || !this.currentChatbot) return;

        // Add user message to chat
        this.addMessageToChat('user', message);
        input.value = '';

        try {
            // Show typing indicator
            this.addTypingIndicator();

            const response = await this.apiCall('/api/chat', {
                method: 'POST',
                body: JSON.stringify({
                    message: message,
                    chatbot_id: this.currentChatbot,
                    conversation_id: this.currentConversation,
                    use_functions: true
                })
            });

            // Remove typing indicator
            this.removeTypingIndicator();

            // Update conversation ID
            this.currentConversation = response.conversation_id;

            // Add assistant response
            this.addMessageToChat('assistant', response.response);

            // Show function calls if any
            if (response.function_calls && response.function_calls.length > 0) {
                this.addFunctionCallsToChat(response.function_calls);
            }

        } catch (error) {
            this.removeTypingIndicator();
            this.addMessageToChat('assistant', 'I apologize, but I encountered an error. Please try again.');
        }
    }

    addMessageToChat(role, content) {
        const messagesContainer = document.getElementById('chat-messages');
        
        // Remove welcome message if it exists
        const welcomeMessage = messagesContainer.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.textContent = content;
        
        messageDiv.appendChild(messageContent);
        messagesContainer.appendChild(messageDiv);
        
        // Scroll to bottom
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    addFunctionCallsToChat(functionCalls) {
        const messagesContainer = document.getElementById('chat-messages');
        
        functionCalls.forEach(call => {
            const functionDiv = document.createElement('div');
            functionDiv.className = 'message assistant function-call';
            functionDiv.innerHTML = `
                <div class="message-content">
                    <small><i class="fas fa-cog"></i> Called function: ${call.name}</small>
                    ${call.result ? `<br><small>Result: ${JSON.stringify(call.result)}</small>` : ''}
                </div>
            `;
            messagesContainer.appendChild(functionDiv);
        });
        
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    addTypingIndicator() {
        const messagesContainer = document.getElementById('chat-messages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message assistant typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-content">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        messagesContainer.appendChild(typingDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    removeTypingIndicator() {
        const typingIndicator = document.querySelector('.typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    clearChatMessages() {
        const messagesContainer = document.getElementById('chat-messages');
        messagesContainer.innerHTML = `
            <div class="welcome-message">
                <i class="fas fa-robot"></i>
                <p>Select a chatbot to start testing!</p>
            </div>
        `;
    }

    // Rendering Methods
    renderChatbots() {
        const container = document.getElementById('chatbots-list');
        
        if (this.chatbots.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-robot" style="font-size: 3rem; color: var(--text-secondary); margin-bottom: 1rem;"></i>
                    <h3>No chatbots yet</h3>
                    <p>Create your first chatbot to get started!</p>
                    <button class="btn btn-primary" onclick="app.switchTab('builder')">
                        <i class="fas fa-plus"></i>
                        Create Chatbot
                    </button>
                </div>
            `;
            return;
        }

        container.innerHTML = this.chatbots.map(bot => `
            <div class="chatbot-card">
                <h3>${bot.name}</h3>
                <p>${bot.description}</p>
                <div class="chatbot-meta">
                    <span><i class="fas fa-brain"></i> ${bot.model}</span>
                    <span><i class="fas fa-comments"></i> ${bot.message_count || 0} messages</span>
                </div>
                <div class="chatbot-actions">
                    <button class="btn btn-primary" onclick="app.testChatbot('${bot.id}')">
                        <i class="fas fa-comments"></i>
                        Test
                    </button>
                    <button class="btn btn-secondary" onclick="app.editChatbot('${bot.id}')">
                        <i class="fas fa-edit"></i>
                        Edit
                    </button>
                    <button class="btn btn-danger" onclick="app.deleteChatbot('${bot.id}')">
                        <i class="fas fa-trash"></i>
                        Delete
                    </button>
                </div>
            </div>
        `).join('');
    }

    renderTemplates() {
        const container = document.getElementById('templates-list');
        
        container.innerHTML = this.templates.map(template => `
            <div class="template-card">
                <h3>${template.name}</h3>
                <p>${template.description}</p>
                <ul class="template-features">
                    <li><i class="fas fa-check"></i> ${template.personality}</li>
                    <li><i class="fas fa-check"></i> Model: ${template.model}</li>
                    ${template.functions_enabled ? '<li><i class="fas fa-check"></i> Function calling enabled</li>' : ''}
                </ul>
                <button class="btn btn-primary" onclick="app.createFromTemplate('${template.id || template.name.toLowerCase().replace(/ /g, '_')}')">
                    <i class="fas fa-plus"></i>
                    Use Template
                </button>
            </div>
        `).join('');
    }

    renderFunctionGrid() {
        const container = document.getElementById('function-grid');
        
        container.innerHTML = this.functions.map(func => `
            <div class="function-item">
                <input type="checkbox" id="func-${func.name}" name="functions" value="${func.name}">
                <label for="func-${func.name}">
                    <strong>${func.name}</strong>
                    <br><small>${func.description}</small>
                </label>
            </div>
        `).join('');
    }

    updateChatBotSelector() {
        const select = document.getElementById('chat-bot-select');
        
        select.innerHTML = '<option value="">Select a bot to test</option>' +
            this.chatbots.map(bot => `
                <option value="${bot.id}">${bot.name}</option>
            `).join('');
    }

    // Utility Methods
    getSelectedFunctions() {
        const checkboxes = document.querySelectorAll('input[name="functions"]:checked');
        return Array.from(checkboxes).map(cb => cb.value);
    }

    toggleFunctionSelection(enabled) {
        const container = document.getElementById('function-selection');
        container.style.display = enabled ? 'block' : 'none';
    }

    resetForm() {
        document.getElementById('chatbot-form').reset();
        document.querySelector('.range-value').textContent = '0.7';
        this.toggleFunctionSelection(true);
    }

    testChatbot(chatbotId) {
        this.switchTab('chat');
        setTimeout(() => {
            document.getElementById('chat-bot-select').value = chatbotId;
            this.selectChatbot(chatbotId);
        }, 100);
    }

    editChatbot(chatbotId) {
        // This would open an edit form - simplified for now
        this.showNotification('Edit functionality coming soon!', 'warning');
    }

    showLoading(show) {
        const overlay = document.getElementById('loading-overlay');
        if (show) {
            overlay.classList.add('show');
        } else {
            overlay.classList.remove('show');
        }
    }

    showNotification(message, type = 'success') {
        const container = document.getElementById('notifications');
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        
        const icon = type === 'success' ? 'check-circle' : 
                    type === 'error' ? 'exclamation-circle' : 
                    'exclamation-triangle';
        
        notification.innerHTML = `
            <i class="fas fa-${icon}"></i>
            <span>${message}</span>
        `;
        
        container.appendChild(notification);
        
        // Remove after 5 seconds
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }
}

// Global functions
function clearChat() {
    if (app.currentConversation) {
        app.apiCall(`/api/conversations/${app.currentConversation}`, {
            method: 'DELETE'
        }).then(() => {
            app.clearChatMessages();
            app.currentConversation = null;
            app.showNotification('Chat cleared', 'success');
        }).catch(() => {
            app.showNotification('Failed to clear chat', 'error');
        });
    } else {
        app.clearChatMessages();
    }
}

function resetForm() {
    app.resetForm();
}

// Initialize the application
const app = new ChatbotBuilder();

// Add some CSS for typing indicator animation
const style = document.createElement('style');
style.textContent = `
    .typing-dots {
        display: flex;
        gap: 4px;
        align-items: center;
    }
    
    .typing-dots span {
        width: 6px;
        height: 6px;
        background: var(--text-secondary);
        border-radius: 50%;
        animation: typing 1.4s infinite ease-in-out;
    }
    
    .typing-dots span:nth-child(1) {
        animation-delay: -0.32s;
    }
    
    .typing-dots span:nth-child(2) {
        animation-delay: -0.16s;
    }
    
    @keyframes typing {
        0%, 80%, 100% {
            transform: scale(0);
        }
        40% {
            transform: scale(1);
        }
    }
    
    .empty-state {
        grid-column: 1 / -1;
        text-align: center;
        padding: 3rem;
        color: var(--text-secondary);
    }
    
    .function-call .message-content {
        background: rgba(99, 102, 241, 0.1);
        border-color: var(--primary-color);
        font-family: monospace;
        font-size: 0.875rem;
    }
`;
document.head.appendChild(style);
