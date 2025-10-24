# Budget Tracker Cognitive Architecture

A sophisticated budget tracking system that uses 4 cognitive layers (Perception, Memory, Decision-Making, and Action) powered by Google Gemini Flash 2.0 for intelligent financial analysis and recommendations.

## 🧠 Architecture Overview

The system consists of four interconnected cognitive layers:

1. **Perception Layer** (`budget_perception.py`) - Uses Gemini Flash 2.0 for understanding budget-related queries
2. **Memory Layer** (`budget_memory.py`) - Manages financial data, user preferences, and historical analysis
3. **Decision Layer** (`budget_decision.py`) - Makes intelligent decisions about budget analysis and recommendations
4. **Action Layer** (`budget_action.py`) - Executes budget calculations and integrates with MCP tools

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
uv pip install -r budget_requirements.txt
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

### 3. Run the System

```bash
uv run main.py
```

## 🎯 Usage

### Basic Usage

```python
from main import BudgetCognitiveArchitecture

# Create the system
budget_system = BudgetCognitiveArchitecture()

# Process a budget request
result = budget_system.process_budget_request("I earn 50000 rupees per month")
print(result['summary'])
```

### Individual Layer Testing

```bash
# Test perception layer with Gemini
uv run budget_perception.py

# Test memory layer
uv run budget_memory.py

# Test decision layer
uv run budget_decision.py

# Test action layer
uv run budget_action.py

# Test complete system
uv run main.py
```

## 🔧 Key Features

### Enhanced Budget Perception with Gemini Flash 2.0

- **Financial Intent Recognition**: Understands budget-related intents (income_input, expense_input, budget_analysis, etc.)
- **Entity Extraction**: Automatically identifies amounts, categories, timeframes, and financial terms
- **Context Awareness**: Maintains conversation history for better budget understanding
- **Confidence Scoring**: Provides reliability metrics for all predictions

### Intelligent Budget Memory Management

- **Multi-tier Memory**: Short-term, long-term, and working memory for financial data
- **Financial Data Storage**: Specialized storage for income, expenses, and analysis results
- **Pattern Recognition**: Learns from user spending patterns and preferences
- **Historical Analysis**: Tracks budget performance over time

### Smart Budget Decision Making

- **Contextual Decisions**: Makes decisions based on current budget state and goals
- **Multi-step Planning**: Creates comprehensive budget analysis plans
- **Risk Assessment**: Considers financial risk tolerance in recommendations
- **Adaptive Learning**: Improves decision-making based on feedback

### Robust Budget Action Execution

- **MCP Tool Integration**: Seamlessly integrates with existing budget tracker tools
- **Parallel Processing**: Handles multiple budget operations simultaneously
- **Error Recovery**: Gracefully handles failures and provides fallbacks
- **Real-time Monitoring**: Tracks execution status and performance

## 📊 Example Output

```
=== Processing Budget Request: 'I earn 50000 rupees per month' ===

1. PERCEPTION LAYER (Gemini Flash 2.0):
   Intent: income_input
   Entities: {'amounts': [50000], 'currency': 'INR', 'timeframe': 'monthly'}
   Confidence: 0.92

2. MEMORY LAYER:
   Retrieved 3 relevant budget memories
   - 50/30/20 budget rule: 50% needs, 30% wants, 20% savings... (Type: preference)
   - Emergency fund should be 3-6 months of expenses... (Type: preference)
   - Housing should not exceed 30% of income... (Type: preference)

3. DECISION LAYER:
   Decision Type: immediate
   Selected Action: Process income sources
   Confidence: 0.85
   Reasoning: Selected budget action: Process income sources. Success probability: 0.90. Priority: HIGH. Time estimate: 5 minutes

4. ACTION LAYER:
   Action Status: completed
   Execution Time: 0.05s
   Output: {'income_sources': {'salary': 50000}, 'total_income': 50000, 'status': 'success'}

5. LEARNING:
   Learned: User asked: I earn 50000 rupees per month, Action: Process income sources...
```

## 🛠️ Customization

### Adding New Budget Intent Types

Modify the prompt in `budget_perception.py`:

```python
prompt = f"""
Analyze the following budget-related user input and extract:
1. Intent (one of: income_input, expense_input, budget_analysis, savings_calculation, 
   budget_comparison, recommendation_request, budget_question, budget_command, custom_intent, unknown)
...
```

### Extending Memory Types

Add new memory types in `budget_memory.py`:

```python
# In _initialize_budget_knowledge()
budget_knowledge = [
    ("Your custom budget knowledge", "custom_type", 0.8, ["tag1", "tag2"]),
    # ... existing items
]
```

### Adding New Action Types

Extend the action handlers in `budget_action.py`:

```python
def _handle_custom_budget_action(self, parameters: Dict[str, Any]) -> Any:
    """Handle custom budget action type"""
    # Your custom logic here
    return {"result": "custom budget action completed"}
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

3. **MCP Connection Issues**
   ```
   Error: MCP session not initialized
   ```
   Solution: Ensure `budget_tracker_tools.py` is available and accessible

### Debug Mode

Enable debug output by setting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Performance Considerations

- **API Latency**: Gemini calls add ~200-500ms per request
- **Rate Limits**: Free tier has usage limits
- **Memory Management**: Automatic cleanup of old financial data
- **Parallel Processing**: Multiple budget operations can run simultaneously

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
- MCP (Model Context Protocol) for tool integration
- The cognitive architecture community for inspiration
- Contributors and testers

## 🔗 Related Files

- `budget_tracker_tools.py` - MCP tools for budget operations (existing)
- `budget_tracker_main.py` - Original budget tracker implementation (existing)
- `main.py` - New cognitive architecture integration
- `budget_perception.py` - Perception layer implementation
- `budget_memory.py` - Memory layer implementation
- `budget_decision.py` - Decision layer implementation
- `budget_action.py` - Action layer implementation
