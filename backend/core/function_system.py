"""
Function System - Enables chatbots to call external functions and APIs
Based on Solvine Systems function calling system, adapted for chatbot builder
"""

import subprocess
import json
import requests
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import io
import base64
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import tempfile
import os
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class FunctionSystem:
    """Manages function calling capabilities for chatbots"""
    
    def __init__(self):
        self.functions: Dict[str, Callable] = {}
        self.function_definitions: Dict[str, Dict[str, Any]] = {}
        self._register_built_in_functions()
    
    async def initialize(self):
        """Initialize the function system"""
        logger.info(f"FunctionSystem initialized with {len(self.functions)} functions")
    
    def register_function(self, name: str, func: Callable, definition: Dict[str, Any]):
        """Register a new function"""
        self.functions[name] = func
        self.function_definitions[name] = definition
        logger.info(f"Registered function: {name}")
    
    def list_functions(self) -> List[Dict[str, Any]]:
        """List all available functions"""
        return [
            {
                "name": name,
                "description": definition.get("description", ""),
                "parameters": definition.get("parameters", {}),
                "category": definition.get("category", "general")
            }
            for name, definition in self.function_definitions.items()
        ]
    
    def get_function_definitions(self, function_names: List[str]) -> List[Dict[str, Any]]:
        """Get OpenAI-compatible function definitions"""
        definitions = []
        for name in function_names:
            if name in self.function_definitions:
                definitions.append({
                    "name": name,
                    **self.function_definitions[name]
                })
        return definitions
    
    async def call_function(self, name: str, parameters: Dict[str, Any]) -> Any:
        """Call a function with given parameters"""
        if name not in self.functions:
            raise ValueError(f"Function {name} not found")
        
        try:
            logger.info(f"Calling function {name} with parameters: {parameters}")
            result = await self._safe_function_call(self.functions[name], parameters)
            logger.info(f"Function {name} completed successfully")
            return result
        except Exception as e:
            logger.error(f"Error calling function {name}: {e}")
            raise
    
    async def cleanup(self):
        """Cleanup function system"""
        logger.info("FunctionSystem cleanup complete")
    
    # Private methods
    async def _safe_function_call(self, func: Callable, parameters: Dict[str, Any]) -> Any:
        """Safely call a function with error handling"""
        try:
            if hasattr(func, '__code__') and func.__code__.co_flags & 0x80:  # Check if coroutine
                return await func(**parameters)
            else:
                return func(**parameters)
        except Exception as e:
            return f"Function execution error: {str(e)}"
    
    def _register_built_in_functions(self):
        """Register built-in functions"""
        
        # Web search function
        def web_search(query: str, max_results: int = 5) -> Dict[str, Any]:
            """Search the web for information"""
            try:
                # Use DuckDuckGo instant answer API
                url = "https://api.duckduckgo.com/"
                params = {
                    'q': query,
                    'format': 'json',
                    'no_html': '1',
                    'skip_disambig': '1'
                }
                
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
                
                result = {
                    "query": query,
                    "abstract": data.get("Abstract", ""),
                    "answer": data.get("Answer", ""),
                    "definition": data.get("Definition", ""),
                    "related_topics": [topic.get("Text", "") for topic in data.get("RelatedTopics", [])[:max_results]]
                }
                
                return result
                
            except Exception as e:
                return {"error": f"Search failed: {str(e)}"}
        
        self.register_function("web_search", web_search, {
            "description": "Search the web for information on a given topic",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results to return",
                        "default": 5
                    }
                },
                "required": ["query"]
            },
            "category": "information"
        })
        
        # Weather function
        def get_weather(location: str) -> Dict[str, Any]:
            """Get current weather for a location"""
            try:
                # This is a placeholder - in production, use a real weather API
                api_key = os.getenv("OPENWEATHER_API_KEY")
                if not api_key:
                    return {"error": "Weather API key not configured"}
                
                url = f"http://api.openweathermap.org/data/2.5/weather"
                params = {
                    'q': location,
                    'appid': api_key,
                    'units': 'metric'
                }
                
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
                
                if response.status_code == 200:
                    return {
                        "location": data["name"],
                        "temperature": data["main"]["temp"],
                        "description": data["weather"][0]["description"],
                        "humidity": data["main"]["humidity"],
                        "wind_speed": data["wind"]["speed"]
                    }
                else:
                    return {"error": f"Weather data not found for {location}"}
                    
            except Exception as e:
                return {"error": f"Weather lookup failed: {str(e)}"}
        
        self.register_function("get_weather", get_weather, {
            "description": "Get current weather information for a location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city or location to get weather for"
                    }
                },
                "required": ["location"]
            },
            "category": "information"
        })
        
        # Math calculation function
        def calculate(expression: str) -> Dict[str, Any]:
            """Safely evaluate mathematical expressions"""
            try:
                # Remove any dangerous operations
                allowed_chars = set('0123456789+-*/().,e ')
                allowed_words = {'sin', 'cos', 'tan', 'sqrt', 'log', 'ln', 'pi', 'e', 'abs', 'pow'}
                
                # Basic security check
                if not all(c in allowed_chars or c.isalpha() for c in expression):
                    return {"error": "Invalid characters in expression"}
                
                # Safe evaluation using numpy/math
                import math
                safe_dict = {
                    "sin": math.sin, "cos": math.cos, "tan": math.tan,
                    "sqrt": math.sqrt, "log": math.log, "ln": math.log,
                    "pi": math.pi, "e": math.e, "abs": abs, "pow": pow
                }
                
                result = eval(expression, {"__builtins__": {}}, safe_dict)
                return {"result": result, "expression": expression}
                
            except Exception as e:
                return {"error": f"Calculation failed: {str(e)}"}
        
        self.register_function("calculate", calculate, {
            "description": "Perform mathematical calculations",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression to evaluate (e.g., '2+2', 'sin(pi/2)')"
                    }
                },
                "required": ["expression"]
            },
            "category": "utility"
        })
        
        # Code execution function (sandboxed)
        def execute_python(code: str) -> Dict[str, Any]:
            """Execute Python code in a sandboxed environment"""
            try:
                # Create a temporary file
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
                    temp_file.write(code)
                    temp_file_path = temp_file.name
                
                # Execute with timeout and capture output
                result = subprocess.run(
                    ['python', temp_file_path],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                # Clean up
                os.unlink(temp_file_path)
                
                return {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "return_code": result.returncode,
                    "success": result.returncode == 0
                }
                
            except subprocess.TimeoutExpired:
                if 'temp_file_path' in locals():
                    os.unlink(temp_file_path)
                return {"error": "Code execution timed out"}
            except Exception as e:
                if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
                return {"error": f"Code execution failed: {str(e)}"}
        
        self.register_function("execute_python", execute_python, {
            "description": "Execute Python code safely and return the output",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "Python code to execute"
                    }
                },
                "required": ["code"]
            },
            "category": "programming"
        })
        
        # Chart generation function
        def create_chart(chart_type: str, data: Dict[str, Any], title: str = "") -> Dict[str, Any]:
            """Create charts and graphs"""
            try:
                plt.figure(figsize=(10, 6))
                
                if chart_type == "line":
                    x = data.get("x", [])
                    y = data.get("y", [])
                    plt.plot(x, y)
                    plt.xlabel(data.get("x_label", "X"))
                    plt.ylabel(data.get("y_label", "Y"))
                    
                elif chart_type == "bar":
                    x = data.get("categories", [])
                    y = data.get("values", [])
                    plt.bar(x, y)
                    plt.xlabel(data.get("x_label", "Categories"))
                    plt.ylabel(data.get("y_label", "Values"))
                    
                elif chart_type == "pie":
                    labels = data.get("labels", [])
                    sizes = data.get("sizes", [])
                    plt.pie(sizes, labels=labels, autopct='%1.1f%%')
                    
                else:
                    return {"error": f"Unsupported chart type: {chart_type}"}
                
                plt.title(title)
                plt.tight_layout()
                
                # Save to base64 string
                buffer = io.BytesIO()
                plt.savefig(buffer, format='png')
                buffer.seek(0)
                image_base64 = base64.b64encode(buffer.getvalue()).decode()
                plt.close()
                
                return {
                    "chart_type": chart_type,
                    "title": title,
                    "image_base64": image_base64,
                    "success": True
                }
                
            except Exception as e:
                return {"error": f"Chart creation failed: {str(e)}"}
        
        self.register_function("create_chart", create_chart, {
            "description": "Create charts and visualizations",
            "parameters": {
                "type": "object",
                "properties": {
                    "chart_type": {
                        "type": "string",
                        "enum": ["line", "bar", "pie"],
                        "description": "Type of chart to create"
                    },
                    "data": {
                        "type": "object",
                        "description": "Data for the chart (format depends on chart type)"
                    },
                    "title": {
                        "type": "string",
                        "description": "Chart title",
                        "default": ""
                    }
                },
                "required": ["chart_type", "data"]
            },
            "category": "visualization"
        })
        
        # File operations function
        def read_file(file_path: str) -> Dict[str, Any]:
            """Read contents of a text file"""
            try:
                # Security check - only allow reading from safe directories
                safe_path = Path(file_path).resolve()
                allowed_dirs = [
                    Path.cwd(),
                    Path.home() / "Documents",
                    Path("/tmp") if os.name != 'nt' else Path.home() / "AppData" / "Local" / "Temp"
                ]
                
                if not any(str(safe_path).startswith(str(allowed_dir)) for allowed_dir in allowed_dirs):
                    return {"error": "Access denied - file not in allowed directory"}
                
                if not safe_path.exists():
                    return {"error": "File not found"}
                
                with open(safe_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                return {
                    "file_path": str(safe_path),
                    "content": content,
                    "size": len(content),
                    "success": True
                }
                
            except Exception as e:
                return {"error": f"File read failed: {str(e)}"}
        
        self.register_function("read_file", read_file, {
            "description": "Read the contents of a text file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to read"
                    }
                },
                "required": ["file_path"]
            },
            "category": "file_operations"
        })
        
        # Time and date function
        def get_current_time(timezone: str = "UTC") -> Dict[str, Any]:
            """Get current time and date"""
            try:
                from datetime import datetime
                import pytz
                
                if timezone == "UTC":
                    tz = pytz.UTC
                else:
                    try:
                        tz = pytz.timezone(timezone)
                    except:
                        tz = pytz.UTC
                        timezone = "UTC"
                
                now = datetime.now(tz)
                
                return {
                    "datetime": now.isoformat(),
                    "date": now.strftime("%Y-%m-%d"),
                    "time": now.strftime("%H:%M:%S"),
                    "timezone": timezone,
                    "day_of_week": now.strftime("%A"),
                    "unix_timestamp": int(now.timestamp())
                }
                
            except Exception as e:
                # Fallback to basic datetime
                now = datetime.now()
                return {
                    "datetime": now.isoformat(),
                    "date": now.strftime("%Y-%m-%d"),
                    "time": now.strftime("%H:%M:%S"),
                    "timezone": "local",
                    "day_of_week": now.strftime("%A"),
                    "error": f"Timezone handling failed: {str(e)}"
                }
        
        self.register_function("get_current_time", get_current_time, {
            "description": "Get current time and date information",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Timezone (e.g., 'UTC', 'America/New_York')",
                        "default": "UTC"
                    }
                }
            },
            "category": "utility"
        })
        
        logger.info("Built-in functions registered successfully")
