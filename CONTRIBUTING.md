# Contributing to AI Chatbot Builder

Thank you for your interest in contributing to AI Chatbot Builder! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Issues
1. Check existing issues to avoid duplicates
2. Use the issue template if available
3. Provide clear reproduction steps
4. Include system information and logs when relevant

### Submitting Changes
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes following our coding standards
4. Add tests for new functionality
5. Update documentation as needed
6. Commit with clear, descriptive messages
7. Push to your branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## 📋 Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-chatbot-builder.git
   cd ai-chatbot-builder
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment**
   ```bash
   cp .env.example .env
   # Add your API keys to .env
   ```

4. **Run tests**
   ```bash
   pytest tests/
   ```

5. **Start development server**
   ```bash
   python backend/main.py
   ```

## 🎯 Areas for Contribution

### High Priority
- [ ] Additional AI model integrations (Claude, Gemini, local models)
- [ ] Enhanced function calling capabilities
- [ ] Improved error handling and user feedback
- [ ] Performance optimizations
- [ ] Security enhancements

### Medium Priority
- [ ] Additional pre-built templates
- [ ] Advanced analytics and insights
- [ ] Multi-language support
- [ ] Voice integration
- [ ] Deployment automation

### Low Priority
- [ ] UI/UX improvements
- [ ] Additional export formats
- [ ] Integration with external platforms
- [ ] Advanced customization options

## 📝 Coding Standards

### Python (Backend)
- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Write docstrings for all functions and classes
- Keep functions focused and small
- Use meaningful variable and function names

### JavaScript (Frontend)
- Use ES6+ features
- Follow consistent naming conventions
- Comment complex logic
- Keep functions pure when possible
- Use async/await for asynchronous operations

### General
- Write self-documenting code
- Add comments for complex business logic
- Keep commits atomic and well-described
- Update tests when changing functionality
- Update documentation for user-facing changes

## 🧪 Testing Guidelines

- Write tests for new functionality
- Ensure existing tests still pass
- Include both unit and integration tests
- Test error conditions and edge cases
- Mock external dependencies (API calls)

## 📚 Documentation

- Update README.md for new features
- Add API documentation for new endpoints
- Include examples in code comments
- Update CHANGELOG.md for all changes
- Keep documentation up-to-date with code changes

## 🔧 Function System Extensions

When adding new functions to the system:

1. **Create the function** in `backend/core/function_system.py`
2. **Register the function** with proper metadata
3. **Add tests** for the new function
4. **Update documentation** with usage examples
5. **Consider security implications** (sandboxing, validation)

Example function registration:
```python
def my_new_function(param1: str, param2: int) -> dict:
    """Description of what this function does"""
    # Implementation here
    return {"result": "success"}

self.register_function("my_new_function", my_new_function, {
    "description": "Description for users",
    "parameters": {
        "type": "object",
        "properties": {
            "param1": {"type": "string", "description": "First parameter"},
            "param2": {"type": "integer", "description": "Second parameter"}
        },
        "required": ["param1", "param2"]
    },
    "category": "utility"
})
```

## 🚀 Release Process

1. Update version numbers
2. Update CHANGELOG.md
3. Run full test suite
4. Create release branch
5. Tag release
6. Update documentation
7. Deploy to production

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙋‍♀️ Questions?

Feel free to open an issue for questions about contributing or reach out to the maintainers.

---

Thank you for helping make AI Chatbot Builder better! 🎉
