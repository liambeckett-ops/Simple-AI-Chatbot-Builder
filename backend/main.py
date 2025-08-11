#!/usr/bin/env python3
"""
AI Chatbot Builder - Main Server
A powerful, user-friendly platform for creating custom AI chatbots

Features:
- Visual chatbot designer
- Multiple AI model integrations
- Function calling capabilities
- Conversation context management
- Real-time testing environment
- Export to various platforms
"""

import sys
import os
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add current directory to path for imports
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from core.chatbot_manager import ChatbotManager
from core.conversation_manager import ConversationManager
from core.function_system import FunctionSystem

# Initialize FastAPI app
app = FastAPI(
    title="AI Chatbot Builder",
    description="Create, customize, and deploy AI chatbots with ease",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on deployment needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_path = current_dir.parent / "frontend" / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Initialize core systems
chatbot_manager = ChatbotManager()
conversation_manager = ConversationManager()
function_system = FunctionSystem()

# Request/Response Models
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[datetime] = None

class ChatRequest(BaseModel):
    message: str
    chatbot_id: str
    conversation_id: Optional[str] = None
    use_functions: bool = True

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    function_calls: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}

class ChatbotConfig(BaseModel):
    name: str
    description: str
    personality: str
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: int = 1000
    system_prompt: str
    functions_enabled: bool = True
    available_functions: List[str] = []

# Root endpoint - serve the main UI
@app.get("/")
async def root():
    """Serve the main chatbot builder interface"""
    frontend_path = current_dir.parent / "frontend" / "index.html"
    if frontend_path.exists():
        return FileResponse(str(frontend_path))
    return {"message": "AI Chatbot Builder API", "docs": "/api/docs"}

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

# Chatbot management endpoints
@app.post("/api/chatbots", response_model=Dict[str, Any])
async def create_chatbot(config: ChatbotConfig):
    """Create a new chatbot with specified configuration"""
    try:
        chatbot_id = await chatbot_manager.create_chatbot(config.dict())
        return {
            "chatbot_id": chatbot_id,
            "message": f"Chatbot '{config.name}' created successfully"
        }
    except Exception as e:
        logger.error(f"Error creating chatbot: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chatbots")
async def list_chatbots():
    """List all available chatbots"""
    return await chatbot_manager.list_chatbots()

@app.get("/api/chatbots/{chatbot_id}")
async def get_chatbot(chatbot_id: str):
    """Get chatbot configuration and details"""
    chatbot = await chatbot_manager.get_chatbot(chatbot_id)
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    return chatbot

@app.put("/api/chatbots/{chatbot_id}")
async def update_chatbot(chatbot_id: str, config: ChatbotConfig):
    """Update chatbot configuration"""
    try:
        await chatbot_manager.update_chatbot(chatbot_id, config.dict())
        return {"message": "Chatbot updated successfully"}
    except Exception as e:
        logger.error(f"Error updating chatbot: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/chatbots/{chatbot_id}")
async def delete_chatbot(chatbot_id: str):
    """Delete a chatbot"""
    try:
        await chatbot_manager.delete_chatbot(chatbot_id)
        return {"message": "Chatbot deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting chatbot: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Chat endpoints
@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_bot(request: ChatRequest):
    """Send a message to a chatbot and get a response"""
    try:
        # Get chatbot configuration
        chatbot = await chatbot_manager.get_chatbot(request.chatbot_id)
        if not chatbot:
            raise HTTPException(status_code=404, detail="Chatbot not found")
        
        # Process the conversation
        response_data = await conversation_manager.process_message(
            message=request.message,
            chatbot_config=chatbot,
            conversation_id=request.conversation_id,
            function_system=function_system if request.use_functions else None
        )
        
        return ChatResponse(**response_data)
    
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/conversations/{conversation_id}")
async def get_conversation_history(conversation_id: str):
    """Get conversation history"""
    try:
        history = await conversation_manager.get_conversation_history(conversation_id)
        return {"conversation_id": conversation_id, "messages": history}
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/conversations/{conversation_id}")
async def clear_conversation(conversation_id: str):
    """Clear conversation history"""
    try:
        await conversation_manager.clear_conversation(conversation_id)
        return {"message": "Conversation cleared successfully"}
    except Exception as e:
        logger.error(f"Error clearing conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Function system endpoints
@app.get("/api/functions")
async def list_available_functions():
    """List all available functions that chatbots can use"""
    return function_system.list_functions()

@app.post("/api/functions/{function_name}/test")
async def test_function(function_name: str, parameters: Dict[str, Any]):
    """Test a function with given parameters"""
    try:
        result = await function_system.call_function(function_name, parameters)
        return {"result": result}
    except Exception as e:
        logger.error(f"Error testing function {function_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Template endpoints
@app.get("/api/templates")
async def list_chatbot_templates():
    """List pre-built chatbot templates"""
    return await chatbot_manager.list_templates()

@app.post("/api/templates/{template_id}/create")
async def create_from_template(template_id: str, name: str):
    """Create a new chatbot from a template"""
    try:
        chatbot_id = await chatbot_manager.create_from_template(template_id, name)
        return {
            "chatbot_id": chatbot_id,
            "message": f"Chatbot created from template '{template_id}'"
        }
    except Exception as e:
        logger.error(f"Error creating from template: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Export endpoints
@app.get("/api/chatbots/{chatbot_id}/export/{format}")
async def export_chatbot(chatbot_id: str, format: str):
    """Export chatbot in various formats (json, python, etc.)"""
    try:
        export_data = await chatbot_manager.export_chatbot(chatbot_id, format)
        return export_data
    except Exception as e:
        logger.error(f"Error exporting chatbot: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Analytics endpoints
@app.get("/api/chatbots/{chatbot_id}/analytics")
async def get_chatbot_analytics(chatbot_id: str):
    """Get usage analytics for a chatbot"""
    try:
        analytics = await chatbot_manager.get_analytics(chatbot_id)
        return analytics
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Resource not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize the application"""
    logger.info("🚀 AI Chatbot Builder starting up...")
    
    # Initialize core systems
    await chatbot_manager.initialize()
    await conversation_manager.initialize()
    await function_system.initialize()
    
    logger.info("✅ AI Chatbot Builder ready!")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 AI Chatbot Builder shutting down...")
    
    # Cleanup resources
    await chatbot_manager.cleanup()
    await conversation_manager.cleanup()
    await function_system.cleanup()
    
    logger.info("✅ Shutdown complete")

if __name__ == "__main__":
    # Development server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
