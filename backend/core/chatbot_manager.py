"""
Chatbot Manager - Core system for managing AI chatbots
Handles creation, configuration, and lifecycle of chatbots
"""

import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class ChatbotManager:
    """Manages chatbot instances and configurations"""
    
    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or Path(__file__).parent.parent / "data"
        self.chatbots_dir = self.data_dir / "chatbots"
        self.templates_dir = self.data_dir / "templates"
        self.chatbots: Dict[str, Dict[str, Any]] = {}
        
    async def initialize(self):
        """Initialize the chatbot manager"""
        # Create data directories
        self.data_dir.mkdir(exist_ok=True)
        self.chatbots_dir.mkdir(exist_ok=True)
        self.templates_dir.mkdir(exist_ok=True)
        
        # Load existing chatbots
        await self._load_chatbots()
        
        # Create default templates if they don't exist
        await self._create_default_templates()
        
        logger.info(f"ChatbotManager initialized with {len(self.chatbots)} chatbots")
    
    async def create_chatbot(self, config: Dict[str, Any]) -> str:
        """Create a new chatbot"""
        chatbot_id = str(uuid.uuid4())
        
        # Add metadata
        chatbot_config = {
            **config,
            "id": chatbot_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "message_count": 0,
            "conversation_count": 0
        }
        
        # Validate configuration
        self._validate_config(chatbot_config)
        
        # Store in memory and persist to disk
        self.chatbots[chatbot_id] = chatbot_config
        await self._save_chatbot(chatbot_id, chatbot_config)
        
        logger.info(f"Created chatbot '{config.get('name', 'Unnamed')}' with ID {chatbot_id}")
        return chatbot_id
    
    async def get_chatbot(self, chatbot_id: str) -> Optional[Dict[str, Any]]:
        """Get chatbot by ID"""
        return self.chatbots.get(chatbot_id)
    
    async def list_chatbots(self) -> List[Dict[str, Any]]:
        """List all chatbots"""
        return list(self.chatbots.values())
    
    async def update_chatbot(self, chatbot_id: str, config: Dict[str, Any]):
        """Update chatbot configuration"""
        if chatbot_id not in self.chatbots:
            raise ValueError(f"Chatbot {chatbot_id} not found")
        
        # Preserve metadata
        existing_config = self.chatbots[chatbot_id]
        updated_config = {
            **config,
            "id": chatbot_id,
            "created_at": existing_config["created_at"],
            "updated_at": datetime.now().isoformat(),
            "message_count": existing_config.get("message_count", 0),
            "conversation_count": existing_config.get("conversation_count", 0)
        }
        
        # Validate configuration
        self._validate_config(updated_config)
        
        # Update in memory and persist
        self.chatbots[chatbot_id] = updated_config
        await self._save_chatbot(chatbot_id, updated_config)
        
        logger.info(f"Updated chatbot {chatbot_id}")
    
    async def delete_chatbot(self, chatbot_id: str):
        """Delete a chatbot"""
        if chatbot_id not in self.chatbots:
            raise ValueError(f"Chatbot {chatbot_id} not found")
        
        # Remove from memory
        del self.chatbots[chatbot_id]
        
        # Remove from disk
        chatbot_file = self.chatbots_dir / f"{chatbot_id}.json"
        if chatbot_file.exists():
            chatbot_file.unlink()
        
        logger.info(f"Deleted chatbot {chatbot_id}")
    
    async def list_templates(self) -> List[Dict[str, Any]]:
        """List all available templates"""
        templates = []
        for template_file in self.templates_dir.glob("*.json"):
            try:
                with open(template_file, 'r', encoding='utf-8') as f:
                    template = json.load(f)
                    template["id"] = template_file.stem
                    templates.append(template)
            except Exception as e:
                logger.error(f"Error loading template {template_file}: {e}")
        
        return templates
    
    async def create_from_template(self, template_id: str, name: str) -> str:
        """Create a chatbot from a template"""
        template_file = self.templates_dir / f"{template_id}.json"
        if not template_file.exists():
            raise ValueError(f"Template {template_id} not found")
        
        try:
            with open(template_file, 'r', encoding='utf-8') as f:
                template = json.load(f)
            
            # Create config from template
            config = {
                "name": name,
                "description": template.get("description", ""),
                "personality": template.get("personality", ""),
                "model": template.get("model", "gpt-3.5-turbo"),
                "temperature": template.get("temperature", 0.7),
                "max_tokens": template.get("max_tokens", 1000),
                "system_prompt": template.get("system_prompt", ""),
                "functions_enabled": template.get("functions_enabled", True),
                "available_functions": template.get("available_functions", [])
            }
            
            return await self.create_chatbot(config)
            
        except Exception as e:
            logger.error(f"Error creating from template {template_id}: {e}")
            raise
    
    async def export_chatbot(self, chatbot_id: str, format: str) -> Dict[str, Any]:
        """Export chatbot in specified format"""
        chatbot = await self.get_chatbot(chatbot_id)
        if not chatbot:
            raise ValueError(f"Chatbot {chatbot_id} not found")
        
        if format == "json":
            return {
                "format": "json",
                "data": chatbot,
                "filename": f"{chatbot['name'].replace(' ', '_')}.json"
            }
        elif format == "python":
            return {
                "format": "python",
                "data": self._generate_python_code(chatbot),
                "filename": f"{chatbot['name'].replace(' ', '_')}.py"
            }
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    async def get_analytics(self, chatbot_id: str) -> Dict[str, Any]:
        """Get analytics for a chatbot"""
        chatbot = await self.get_chatbot(chatbot_id)
        if not chatbot:
            raise ValueError(f"Chatbot {chatbot_id} not found")
        
        return {
            "chatbot_id": chatbot_id,
            "name": chatbot.get("name", "Unknown"),
            "created_at": chatbot.get("created_at"),
            "message_count": chatbot.get("message_count", 0),
            "conversation_count": chatbot.get("conversation_count", 0),
            "last_used": chatbot.get("last_used"),
            "model": chatbot.get("model", "unknown"),
            "functions_enabled": chatbot.get("functions_enabled", False)
        }
    
    async def increment_usage(self, chatbot_id: str, conversation_started: bool = False):
        """Increment usage statistics"""
        if chatbot_id in self.chatbots:
            self.chatbots[chatbot_id]["message_count"] += 1
            self.chatbots[chatbot_id]["last_used"] = datetime.now().isoformat()
            
            if conversation_started:
                self.chatbots[chatbot_id]["conversation_count"] += 1
            
            # Save updated statistics
            await self._save_chatbot(chatbot_id, self.chatbots[chatbot_id])
    
    async def cleanup(self):
        """Cleanup resources"""
        logger.info("ChatbotManager cleanup complete")
    
    # Private methods
    async def _load_chatbots(self):
        """Load chatbots from disk"""
        for chatbot_file in self.chatbots_dir.glob("*.json"):
            try:
                with open(chatbot_file, 'r', encoding='utf-8') as f:
                    chatbot = json.load(f)
                    self.chatbots[chatbot["id"]] = chatbot
            except Exception as e:
                logger.error(f"Error loading chatbot {chatbot_file}: {e}")
    
    async def _save_chatbot(self, chatbot_id: str, config: Dict[str, Any]):
        """Save chatbot to disk"""
        chatbot_file = self.chatbots_dir / f"{chatbot_id}.json"
        try:
            with open(chatbot_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving chatbot {chatbot_id}: {e}")
            raise
    
    def _validate_config(self, config: Dict[str, Any]):
        """Validate chatbot configuration"""
        required_fields = ["name", "description", "personality", "system_prompt"]
        for field in required_fields:
            if field not in config or not config[field]:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate model
        valid_models = [
            "gpt-3.5-turbo", "gpt-4", "gpt-4-turbo-preview",
            "claude-3-sonnet", "claude-3-haiku", "claude-3-opus"
        ]
        if config.get("model") not in valid_models:
            logger.warning(f"Unknown model: {config.get('model')}")
        
        # Validate parameters
        if not (0.0 <= config.get("temperature", 0.7) <= 2.0):
            raise ValueError("Temperature must be between 0.0 and 2.0")
        
        if not (1 <= config.get("max_tokens", 1000) <= 8000):
            raise ValueError("Max tokens must be between 1 and 8000")
    
    async def _create_default_templates(self):
        """Create default chatbot templates"""
        templates = [
            {
                "name": "Customer Support Bot",
                "description": "A helpful customer support assistant",
                "personality": "Professional, patient, and solution-oriented",
                "system_prompt": "You are a customer support assistant. Be helpful, professional, and always try to solve the customer's problems. If you can't resolve an issue, escalate to a human agent.",
                "model": "gpt-3.5-turbo",
                "temperature": 0.3,
                "max_tokens": 1000,
                "functions_enabled": True,
                "available_functions": ["search_knowledge_base", "create_ticket", "get_order_status"]
            },
            {
                "name": "Creative Writing Assistant",
                "description": "An AI assistant for creative writing and storytelling",
                "personality": "Creative, imaginative, and encouraging",
                "system_prompt": "You are a creative writing assistant. Help users with storytelling, character development, plot ideas, and writing techniques. Be inspiring and constructive.",
                "model": "gpt-4",
                "temperature": 0.8,
                "max_tokens": 2000,
                "functions_enabled": True,
                "available_functions": ["generate_character", "plot_generator", "writing_prompts"]
            },
            {
                "name": "Code Mentor",
                "description": "A programming mentor and code reviewer",
                "personality": "Knowledgeable, patient, and educational",
                "system_prompt": "You are a programming mentor. Help users learn coding concepts, review their code, and provide educational explanations. Focus on best practices and learning.",
                "model": "gpt-4",
                "temperature": 0.2,
                "max_tokens": 1500,
                "functions_enabled": True,
                "available_functions": ["code_execution", "code_review", "documentation_search"]
            },
            {
                "name": "Personal Assistant",
                "description": "A general-purpose personal assistant",
                "personality": "Friendly, organized, and proactive",
                "system_prompt": "You are a personal assistant. Help with scheduling, reminders, information lookup, and general tasks. Be organized and proactive in your assistance.",
                "model": "gpt-3.5-turbo",
                "temperature": 0.5,
                "max_tokens": 1000,
                "functions_enabled": True,
                "available_functions": ["web_search", "weather", "calendar", "reminders"]
            }
        ]
        
        for template in templates:
            template_file = self.templates_dir / f"{template['name'].lower().replace(' ', '_')}.json"
            if not template_file.exists():
                try:
                    with open(template_file, 'w', encoding='utf-8') as f:
                        json.dump(template, f, indent=2, ensure_ascii=False)
                except Exception as e:
                    logger.error(f"Error creating template {template['name']}: {e}")
    
    def _generate_python_code(self, chatbot: Dict[str, Any]) -> str:
        """Generate Python code for a chatbot"""
        code = f'''#!/usr/bin/env python3
"""
{chatbot.get("name", "Chatbot")} - Generated by AI Chatbot Builder
{chatbot.get("description", "")}
"""

import openai
from typing import List, Dict, Any

class {chatbot.get("name", "Chatbot").replace(" ", "")}:
    """
    {chatbot.get("description", "")}
    Personality: {chatbot.get("personality", "")}
    """
    
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)
        self.model = "{chatbot.get("model", "gpt-3.5-turbo")}"
        self.temperature = {chatbot.get("temperature", 0.7)}
        self.max_tokens = {chatbot.get("max_tokens", 1000)}
        self.system_prompt = """{chatbot.get("system_prompt", "")}"""
        self.conversation_history = []
    
    def chat(self, message: str) -> str:
        """Send a message and get a response"""
        # Add user message to history
        self.conversation_history.append({{"role": "user", "content": message}})
        
        # Prepare messages for API
        messages = [
            {{"role": "system", "content": self.system_prompt}},
            *self.conversation_history
        ]
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            assistant_message = response.choices[0].message.content
            
            # Add assistant response to history
            self.conversation_history.append({{"role": "assistant", "content": assistant_message}})
            
            return assistant_message
            
        except Exception as e:
            return f"Error: {{str(e)}}"
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []

# Example usage
if __name__ == "__main__":
    # Initialize the chatbot
    bot = {chatbot.get("name", "Chatbot").replace(" ", "")}("your-api-key-here")
    
    # Chat with the bot
    while True:
        user_input = input("You: ")
        if user_input.lower() in ['quit', 'exit', 'bye']:
            break
        
        response = bot.chat(user_input)
        print(f"Bot: {{response}}")
'''
        return code
