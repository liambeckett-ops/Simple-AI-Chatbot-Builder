#!/usr/bin/env python3
"""
Basic tests for the AI Chatbot Builder
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import pytest
import asyncio
from core.chatbot_manager import ChatbotManager
from core.conversation_manager import ConversationManager
from core.function_system import FunctionSystem

class TestChatbotManager:
    """Test the chatbot manager functionality"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.manager = ChatbotManager()
        asyncio.run(self.manager.initialize())
    
    def test_create_chatbot(self):
        """Test creating a new chatbot"""
        config = {
            "name": "Test Bot",
            "description": "A test chatbot",
            "personality": "Friendly",
            "model": "gpt-3.5-turbo",
            "temperature": 0.7,
            "system_prompt": "You are a test assistant",
            "functions_enabled": True,
            "available_functions": ["web_search"]
        }
        
        chatbot_id = asyncio.run(self.manager.create_chatbot(config))
        assert chatbot_id is not None
        assert len(chatbot_id) > 0
        
        # Verify the chatbot was created
        chatbot = asyncio.run(self.manager.get_chatbot(chatbot_id))
        assert chatbot is not None
        assert chatbot["name"] == "Test Bot"
        assert chatbot["description"] == "A test chatbot"
    
    def test_list_chatbots(self):
        """Test listing chatbots"""
        chatbots = asyncio.run(self.manager.list_chatbots())
        assert isinstance(chatbots, list)
    
    def test_invalid_config(self):
        """Test creating a chatbot with invalid config"""
        invalid_config = {
            "name": "",  # Invalid: empty name
            "description": "Test",
            "personality": "Test",
            "system_prompt": "Test"
        }
        
        with pytest.raises(ValueError):
            asyncio.run(self.manager.create_chatbot(invalid_config))

class TestFunctionSystem:
    """Test the function calling system"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.function_system = FunctionSystem()
        asyncio.run(self.function_system.initialize())
    
    def test_list_functions(self):
        """Test listing available functions"""
        functions = self.function_system.list_functions()
        assert isinstance(functions, list)
        assert len(functions) > 0
        
        # Check that basic functions are available
        function_names = [f["name"] for f in functions]
        assert "calculate" in function_names
        assert "get_current_time" in function_names
    
    def test_calculate_function(self):
        """Test the calculate function"""
        result = asyncio.run(self.function_system.call_function("calculate", {"expression": "2+2"}))
        assert result["result"] == 4
        
        # Test invalid expression
        result = asyncio.run(self.function_system.call_function("calculate", {"expression": "invalid"}))
        assert "error" in result
    
    def test_time_function(self):
        """Test the get_current_time function"""
        result = asyncio.run(self.function_system.call_function("get_current_time", {}))
        assert "datetime" in result
        assert "date" in result
        assert "time" in result

class TestConversationManager:
    """Test the conversation management system"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.conv_manager = ConversationManager()
        asyncio.run(self.conv_manager.initialize())
    
    def test_conversation_creation(self):
        """Test creating a new conversation"""
        # This test would require a mock OpenAI client
        # For now, just test basic functionality
        conversations = asyncio.run(self.conv_manager.list_conversations())
        assert isinstance(conversations, list)

def test_imports():
    """Test that all modules can be imported"""
    from core.chatbot_manager import ChatbotManager
    from core.conversation_manager import ConversationManager
    from core.function_system import FunctionSystem
    
    assert ChatbotManager is not None
    assert ConversationManager is not None
    assert FunctionSystem is not None

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
