# AI Chatbot Builder

A powerful, user-friendly platform for creating custom AI chatbots with visual design tools, function calling capabilities, and real-time testing.

![AI Chatbot Builder](https://via.placeholder.com/800x400/6366f1/ffffff?text=AI+Chatbot+Builder)

## 🚀 Features

### ✨ **Visual Chatbot Designer**
- Intuitive web interface for creating chatbots
- Real-time configuration with instant preview
- No coding required for basic chatbot creation

### 🧠 **Multiple AI Models**
- Support for GPT-3.5 Turbo, GPT-4, and GPT-4 Turbo
- Configurable temperature and token limits
- Model-specific optimizations

### 🛠 **Function Calling System**
- Built-in functions: web search, weather, calculations, code execution
- Chart generation and data visualization
- File operations and time/date utilities
- Extensible function system for custom tools

### 💬 **Advanced Conversation Management**
- Context-aware conversations with memory
- Conversation history and analytics
- Multiple concurrent conversations

### 📋 **Pre-built Templates**
- Customer Support Bot
- Creative Writing Assistant
- Code Mentor
- Personal Assistant
- Easily customizable templates

### 🔄 **Export & Deploy**
- Export chatbots as standalone Python scripts
- JSON configuration export
- Ready for integration into existing systems

### 📊 **Analytics & Monitoring**
- Usage statistics and conversation metrics
- Performance monitoring
- Error tracking and debugging tools

## 🛠 Installation

### Prerequisites
- Python 3.8 or higher
- OpenAI API key (for AI model access)
- Optional: OpenWeatherMap API key (for weather functions)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-chatbot-builder.git
   cd ai-chatbot-builder
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Create .env file
   echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
   echo "OPENWEATHER_API_KEY=your_weather_api_key_here" >> .env
   ```

4. **Run the application**
   ```bash
   cd backend
   python main.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8080` to start building chatbots!

## 📖 Usage Guide

### Creating Your First Chatbot

1. **Navigate to "Create Bot"**
   - Click the "Create Bot" tab in the navigation

2. **Configure Basic Settings**
   - **Name**: Give your chatbot a memorable name
   - **Description**: Describe what your chatbot does
   - **Personality**: Define the chatbot's character and tone

3. **Choose AI Model & Parameters**
   - **Model**: Select from GPT-3.5 Turbo, GPT-4, or GPT-4 Turbo
   - **Temperature**: Adjust creativity (0 = focused, 2 = creative)
   - **System Prompt**: Define the chatbot's role and behavior

4. **Enable Functions (Optional)**
   - Toggle function calling to give your chatbot access to tools
   - Select specific functions like web search, calculations, etc.

5. **Create & Test**
   - Click "Create Chatbot" to save your configuration
   - Switch to "Test Chat" to interact with your new chatbot

### Using Templates

1. **Browse Templates**
   - Go to the "Templates" tab to see pre-built chatbots

2. **Select a Template**
   - Choose a template that matches your needs
   - Click "Use Template" and provide a name

3. **Customize**
   - The template will be created as a new chatbot
   - Edit it in the dashboard to customize further

### Testing and Iteration

1. **Real-time Testing**
   - Use the "Test Chat" interface to interact with your chatbots
   - Test different conversation flows and scenarios

2. **Monitor Performance**
   - Check analytics in the dashboard
   - Review conversation history and user interactions

3. **Iterate and Improve**
   - Adjust system prompts based on test results
   - Fine-tune temperature and function settings

## 🔧 API Reference

### Chatbot Management

```python
# Create a new chatbot
POST /api/chatbots
{
    "name": "My Bot",
    "description": "A helpful assistant",
    "personality": "Friendly and professional",
    "model": "gpt-3.5-turbo",
    "temperature": 0.7,
    "system_prompt": "You are a helpful assistant...",
    "functions_enabled": true,
    "available_functions": ["web_search", "calculate"]
}

# List all chatbots
GET /api/chatbots

# Get specific chatbot
GET /api/chatbots/{chatbot_id}

# Update chatbot
PUT /api/chatbots/{chatbot_id}

# Delete chatbot
DELETE /api/chatbots/{chatbot_id}
```

### Chat Interface

```python
# Send a message
POST /api/chat
{
    "message": "Hello, how are you?",
    "chatbot_id": "uuid-here",
    "conversation_id": "optional-uuid",
    "use_functions": true
}

# Get conversation history
GET /api/conversations/{conversation_id}

# Clear conversation
DELETE /api/conversations/{conversation_id}
```

### Functions

```python
# List available functions
GET /api/functions

# Test a function
POST /api/functions/{function_name}/test
{
    "parameters": {
        "query": "test search"
    }
}
```

## 🧩 Available Functions

### Information & Search
- **web_search**: Search the web for information
- **get_weather**: Get current weather for any location
- **get_current_time**: Get time and date information

### Utilities
- **calculate**: Perform mathematical calculations
- **execute_python**: Run Python code safely
- **read_file**: Read text file contents

### Visualization
- **create_chart**: Generate charts and graphs (line, bar, pie)

## 🔌 Extending the System

### Adding Custom Functions

```python
# In backend/core/function_system.py

def my_custom_function(parameter1: str, parameter2: int) -> dict:
    """Your custom function"""
    # Implementation here
    return {"result": "success"}

# Register the function
function_system.register_function("my_custom_function", my_custom_function, {
    "description": "Description of what this function does",
    "parameters": {
        "type": "object",
        "properties": {
            "parameter1": {"type": "string", "description": "First parameter"},
            "parameter2": {"type": "integer", "description": "Second parameter"}
        },
        "required": ["parameter1", "parameter2"]
    },
    "category": "custom"
})
```

### Creating Custom Templates

```json
{
    "name": "My Custom Template",
    "description": "A specialized chatbot for...",
    "personality": "Professional and knowledgeable",
    "system_prompt": "You are a specialized assistant for...",
    "model": "gpt-4",
    "temperature": 0.3,
    "max_tokens": 1500,
    "functions_enabled": true,
    "available_functions": ["web_search", "calculate"]
}
```

## 🚀 Deployment

### Local Development
```bash
cd backend
python main.py
```

### Production Deployment

1. **Using Docker** (Recommended)
   ```dockerfile
   FROM python:3.9-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY . .
   EXPOSE 8080
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
   ```

2. **Using Gunicorn**
   ```bash
   gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8080
   ```

## 📊 Architecture

```
AI Chatbot Builder/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── core/
│   │   ├── chatbot_manager.py    # Chatbot lifecycle management
│   │   ├── conversation_manager.py # Chat and context handling
│   │   └── function_system.py     # Function calling system
│   └── data/                # Persistent storage
├── frontend/
│   ├── index.html          # Main UI
│   └── static/
│       ├── css/style.css   # Styling
│       └── js/app.js       # Frontend logic
└── docs/                   # Documentation
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/) for the backend
- Powered by [OpenAI](https://openai.com/) for AI capabilities (requires your personal key)
- UI inspired by modern design principles
- Function calling system based on OpenAI's function calling API

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/liambeckett-ops/ai-chatbot-builder/issues)
- **Documentation**: [Full Documentation](https://github.com/liambeckett-ops/ai-chatbot-builder/wiki)
- **Community**: [Discord Server](https://discord.gg/thesaltoftheearth)

---

**Made with ❤️ by Liam Beckett**

*Start building amazing AI chatbots today!*
