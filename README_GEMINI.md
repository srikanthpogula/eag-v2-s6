# Cognitive Architecture with Google Gemini Flash 2.0

This project implements a 4-layer cognitive architecture using Google Gemini Flash 2.0 as the LLM for advanced natural language understanding.

## 🧠 Architecture Overview

The system consists of four interconnected layers:

1. **Perception Layer** (`perception.py`) - Uses Gemini Flash 2.0 for intent recognition and entity extraction
2. **Memory Layer** (`memory.py`) - Manages short-term, long-term, and working memory
3. **Decision Layer** (`decision.py`) - Makes intelligent decisions based on perception and memory
4. **Action Layer** (`action.py`) - Executes decisions and provides feedback

## 🚀 Setup Instructions

### 0. Install uv (if not already installed)

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or using pip
pip install uv
```

> **Why uv?** uv is a fast Python package installer and resolver, written in Rust. It's significantly faster than pip and provides better dependency resolution.

### 1. Install Dependencies

```bash
uv pip install -r requirements.txt
```

### 2. Get Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Set the environment variable:

**Windows:**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY=your_api_key_here
```

**Or create a `.env` file:**
```
GEMINI_API_KEY=your_api_key_here
```

### 3. Run Setup Script

```bash
python setup_gemini.py
```

This will:
- Check if dependencies are installed
- Verify your API key
- Test the Gemini connection
- Run a complete system test

## 🎯 Usage

### Basic Usage

```python
from cognitive_architecture import CognitiveArchitecture

# Create the system
system = CognitiveArchitecture()

# Process a request
result = system.process_request("Create a Python script for data analysis")
print(result['summary'])
```

### Individual Layer Testing

```bash
# Test perception layer with Gemini
python perception.py

# Test memory layer
python memory.py

# Test decision layer
python decision.py

# Test action layer
python action.py

# Test complete system
python cognitive_architecture.py
```

## 🔧 Key Features

### Enhanced Perception with Gemini Flash 2.0

- **Advanced Intent Recognition**: Uses Gemini's understanding to classify user intents
- **Entity Extraction**: Automatically identifies key concepts and topics
- **Context Awareness**: Maintains conversation history for better understanding
- **Confidence Scoring**: Provides confidence levels for all predictions

### Robust Error Handling

- **API Fallback**: Falls back to rule-based processing if Gemini is unavailable
- **Graceful Degradation**: System continues to function even with API issues
- **Error Recovery**: Automatically retries and recovers from temporary failures

### Memory Management

- **Multi-tier Memory**: Short-term, long-term, and working memory systems
- **Semantic Search**: Intelligent memory retrieval based on context
- **Learning Integration**: Automatically learns from interactions

## 📊 Example Output

```
=== Processing Request: 'Create a Python script for data analysis' ===

1. PERCEPTION LAYER (Gemini Flash 2.0):
   Intent: command
   Entities: {'task': 'create', 'language': 'python', 'domain': 'data analysis'}
   Confidence: 0.92

2. MEMORY LAYER:
   Retrieved 3 relevant memories
   - Python is a versatile programming language... (Type: fact)
   - Users often need help with data analysis... (Type: experience)
   - Code should be well-documented and clean... (Type: skill)

3. DECISION LAYER:
   Decision Type: planned
   Selected Action: Create requested file
   Confidence: 0.85
   Reasoning: Selected action: Create requested file. Success probability: 0.80. Priority: HIGH. Time estimate: 15 minutes

4. ACTION LAYER:
   Action Status: completed
   Execution Time: 0.05s
   Output: {'code': '...', 'filename': 'generated_20241201_143022.py', 'code_type': 'python'}

5. LEARNING:
   Learned: User asked: Create a Python script for data analysis, Action: Create requested file...
```

## 🛠️ Customization

### Adding New Intent Types

Modify the prompt in `perception.py`:

```python
prompt = f"""
Analyze the following user input and extract:
1. Intent (one of: question, command, request, greeting, information, custom_intent, unknown)
2. Entities (key concepts, objects, or topics mentioned)
3. Confidence score (0.0 to 1.0)
...
```

### Extending Memory Types

Add new memory types in `memory.py`:

```python
# In _initialize_knowledge()
knowledge_items = [
    ("Your custom knowledge", "custom_type", 0.8, ["tag1", "tag2"]),
    # ... existing items
]
```

### Adding New Action Types

Extend the action handlers in `action.py`:

```python
def _handle_custom_action(self, parameters: Dict[str, Any]) -> Any:
    """Handle custom action type"""
    # Your custom logic here
    return {"result": "custom action completed"}
```

## 🔍 Troubleshooting

### Common Issues

1. **API Key Not Found**
   ```
   Error: GEMINI_API_KEY environment variable not set
   ```
   Solution: Set the environment variable or create a `.env` file

2. **Import Errors**
   ```
   ModuleNotFoundError: No module named 'google.generativeai'
   ```
   Solution: Run `uv pip install google-generativeai`

3. **API Rate Limits**
   ```
   Error: Quota exceeded
   ```
   Solution: Wait and retry, or check your API quota

### Debug Mode

Enable debug output by setting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Performance Considerations

- **API Latency**: Gemini calls add ~200-500ms per request
- **Rate Limits**: Free tier has usage limits
- **Caching**: Consider implementing response caching for repeated queries
- **Batch Processing**: Process multiple requests together when possible

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Google Gemini Flash 2.0 for advanced language understanding
- The cognitive architecture community for inspiration
- Contributors and testers
