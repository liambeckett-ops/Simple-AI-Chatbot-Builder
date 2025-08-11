"""
Conversation Manager - Handles chat conversations and context
Based on Solvine Systems conversation context manager, simplified for chatbot builder
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import logging
import openai

logger = logging.getLogger(__name__)

@dataclass
class ConversationMessage:
    """Represents a single message in a conversation"""
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: datetime
    function_call: Optional[Dict[str, Any]] = None
    function_response: Optional[Dict[str, Any]] = None

class ConversationManager:
    """Manages conversations between users and chatbots"""
    
    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or Path(__file__).parent.parent / "data"
        self.conversations_dir = self.data_dir / "conversations"
        self.conversations: Dict[str, List[ConversationMessage]] = {}
        self.max_history_length = 50  # Maximum messages to keep in memory
        self.context_window = 20  # Messages to send to AI model
        
        # Initialize OpenAI client (will be configured with API key)
        self.openai_client = None
    
    async def initialize(self):
        """Initialize the conversation manager"""
        # Create data directories
        self.conversations_dir.mkdir(parents=True, exist_ok=True)
        
        # Load existing conversations
        await self._load_conversations()
        
        # Initialize OpenAI client
        try:
            # Check for API key in environment or config
            import os
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key and api_key != "demo_key_replace_with_real_key":
                self.openai_client = openai.OpenAI(api_key=api_key)
                logger.info("OpenAI client initialized")
            else:
                logger.warning("No OpenAI API key found. Set OPENAI_API_KEY environment variable.")
                self.openai_client = None
        except Exception as e:
            logger.error(f"Error initializing OpenAI client: {e}")
            self.openai_client = None
        
        logger.info(f"ConversationManager initialized with {len(self.conversations)} conversations")
    
    async def process_message(
        self,
        message: str,
        chatbot_config: Dict[str, Any],
        conversation_id: Optional[str] = None,
        function_system = None
    ) -> Dict[str, Any]:
        """Process a user message and generate a response"""
        
        # Create or get conversation
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
        
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = []
        
        # Add user message to conversation
        user_message = ConversationMessage(
            role="user",
            content=message,
            timestamp=datetime.now()
        )
        self.conversations[conversation_id].append(user_message)
        
        try:
            # Generate response using AI model
            response_content, function_calls = await self._generate_response(
                conversation_id=conversation_id,
                chatbot_config=chatbot_config,
                function_system=function_system
            )
            
            # Add assistant response to conversation
            assistant_message = ConversationMessage(
                role="assistant",
                content=response_content,
                timestamp=datetime.now(),
                function_call=function_calls[0] if function_calls else None
            )
            self.conversations[conversation_id].append(assistant_message)
            
            # Trim conversation history if needed
            await self._trim_conversation(conversation_id)
            
            # Save conversation to disk
            await self._save_conversation(conversation_id)
            
            # Update chatbot usage statistics
            from .chatbot_manager import ChatbotManager
            # This would be injected in a real implementation
            
            return {
                "response": response_content,
                "conversation_id": conversation_id,
                "function_calls": function_calls,
                "metadata": {
                    "model": chatbot_config.get("model", "gpt-3.5-turbo"),
                    "timestamp": datetime.now().isoformat(),
                    "message_count": len(self.conversations[conversation_id])
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            # Add error message to conversation
            error_message = ConversationMessage(
                role="assistant",
                content=f"I apologize, but I encountered an error: {str(e)}",
                timestamp=datetime.now()
            )
            self.conversations[conversation_id].append(error_message)
            
            return {
                "response": f"I apologize, but I encountered an error: {str(e)}",
                "conversation_id": conversation_id,
                "function_calls": [],
                "metadata": {
                    "error": True,
                    "timestamp": datetime.now().isoformat()
                }
            }
    
    async def get_conversation_history(self, conversation_id: str) -> List[Dict[str, Any]]:
        """Get conversation history as a list of dictionaries"""
        if conversation_id not in self.conversations:
            return []
        
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
                "function_call": msg.function_call,
                "function_response": msg.function_response
            }
            for msg in self.conversations[conversation_id]
        ]
    
    async def clear_conversation(self, conversation_id: str):
        """Clear a conversation"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            
            # Remove from disk
            conversation_file = self.conversations_dir / f"{conversation_id}.json"
            if conversation_file.exists():
                conversation_file.unlink()
            
            logger.info(f"Cleared conversation {conversation_id}")
    
    async def list_conversations(self) -> List[Dict[str, Any]]:
        """List all conversations with metadata"""
        conversations = []
        for conv_id, messages in self.conversations.items():
            if messages:
                conversations.append({
                    "id": conv_id,
                    "message_count": len(messages),
                    "last_message": messages[-1].timestamp.isoformat(),
                    "first_message": messages[0].timestamp.isoformat()
                })
        
        return sorted(conversations, key=lambda x: x["last_message"], reverse=True)
    
    async def cleanup(self):
        """Cleanup resources and save conversations"""
        logger.info("Saving all conversations before cleanup...")
        for conversation_id in self.conversations:
            await self._save_conversation(conversation_id)
        logger.info("ConversationManager cleanup complete")
    
    # Private methods
    async def _generate_response(
        self,
        conversation_id: str,
        chatbot_config: Dict[str, Any],
        function_system = None
    ) -> tuple[str, List[Dict[str, Any]]]:
        """Generate AI response using configured model"""
        
        if not self.openai_client:
            return "I apologize, but the AI service is not properly configured. Please check the API key.", []
        
        # Prepare messages for the AI model
        messages = await self._prepare_messages(conversation_id, chatbot_config)
        
        try:
            # Prepare function definitions if functions are enabled
            functions = None
            if (chatbot_config.get("functions_enabled", False) and 
                function_system and 
                chatbot_config.get("available_functions")):
                
                functions = function_system.get_function_definitions(
                    chatbot_config["available_functions"]
                )
            
            # Call OpenAI API
            response_kwargs = {
                "model": chatbot_config.get("model", "gpt-3.5-turbo"),
                "messages": messages,
                "temperature": chatbot_config.get("temperature", 0.7),
                "max_tokens": chatbot_config.get("max_tokens", 1000)
            }
            
            if functions:
                response_kwargs["functions"] = functions
                response_kwargs["function_call"] = "auto"
            
            response = self.openai_client.chat.completions.create(**response_kwargs)
            
            message = response.choices[0].message
            function_calls = []
            
            # Handle function calls
            if hasattr(message, 'function_call') and message.function_call:
                function_call = {
                    "name": message.function_call.name,
                    "arguments": json.loads(message.function_call.arguments)
                }
                
                # Execute function if function_system is available
                if function_system:
                    try:
                        function_result = await function_system.call_function(
                            function_call["name"],
                            function_call["arguments"]
                        )
                        function_calls.append({
                            **function_call,
                            "result": function_result
                        })
                        
                        # Generate follow-up response with function result
                        messages.append({
                            "role": "assistant",
                            "content": None,
                            "function_call": message.function_call
                        })
                        messages.append({
                            "role": "function",
                            "name": function_call["name"],
                            "content": json.dumps(function_result)
                        })
                        
                        # Get final response
                        follow_up_response = self.openai_client.chat.completions.create(
                            model=chatbot_config.get("model", "gpt-3.5-turbo"),
                            messages=messages,
                            temperature=chatbot_config.get("temperature", 0.7),
                            max_tokens=chatbot_config.get("max_tokens", 1000)
                        )
                        
                        return follow_up_response.choices[0].message.content, function_calls
                        
                    except Exception as e:
                        logger.error(f"Error executing function: {e}")
                        return f"I tried to use a function but encountered an error: {str(e)}", function_calls
                else:
                    function_calls.append(function_call)
            
            return message.content or "I apologize, but I couldn't generate a response.", function_calls
            
        except Exception as e:
            logger.error(f"Error calling AI model: {e}")
            raise
    
    async def _prepare_messages(self, conversation_id: str, chatbot_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prepare messages for AI model with proper context window"""
        messages = []
        
        # Add system prompt
        system_prompt = chatbot_config.get("system_prompt", "You are a helpful AI assistant.")
        messages.append({"role": "system", "content": system_prompt})
        
        # Add conversation history (limited by context window)
        conversation = self.conversations.get(conversation_id, [])
        
        # Take the most recent messages within context window
        recent_messages = conversation[-self.context_window:]
        
        for msg in recent_messages:
            message_dict = {"role": msg.role, "content": msg.content}
            
            # Add function call information if present
            if msg.function_call:
                message_dict["function_call"] = msg.function_call
            
            messages.append(message_dict)
        
        return messages
    
    async def _trim_conversation(self, conversation_id: str):
        """Trim conversation to maximum history length"""
        if conversation_id in self.conversations:
            conversation = self.conversations[conversation_id]
            if len(conversation) > self.max_history_length:
                # Keep the most recent messages
                self.conversations[conversation_id] = conversation[-self.max_history_length:]
                logger.debug(f"Trimmed conversation {conversation_id} to {self.max_history_length} messages")
    
    async def _load_conversations(self):
        """Load conversations from disk"""
        for conversation_file in self.conversations_dir.glob("*.json"):
            try:
                conversation_id = conversation_file.stem
                with open(conversation_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                messages = []
                for msg_data in data.get("messages", []):
                    message = ConversationMessage(
                        role=msg_data["role"],
                        content=msg_data["content"],
                        timestamp=datetime.fromisoformat(msg_data["timestamp"]),
                        function_call=msg_data.get("function_call"),
                        function_response=msg_data.get("function_response")
                    )
                    messages.append(message)
                
                self.conversations[conversation_id] = messages
                
            except Exception as e:
                logger.error(f"Error loading conversation {conversation_file}: {e}")
    
    async def _save_conversation(self, conversation_id: str):
        """Save conversation to disk"""
        if conversation_id not in self.conversations:
            return
        
        conversation_file = self.conversations_dir / f"{conversation_id}.json"
        try:
            messages_data = []
            for msg in self.conversations[conversation_id]:
                messages_data.append({
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "function_call": msg.function_call,
                    "function_response": msg.function_response
                })
            
            data = {
                "conversation_id": conversation_id,
                "created_at": self.conversations[conversation_id][0].timestamp.isoformat() if self.conversations[conversation_id] else datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "message_count": len(self.conversations[conversation_id]),
                "messages": messages_data
            }
            
            with open(conversation_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            logger.error(f"Error saving conversation {conversation_id}: {e}")
            raise
