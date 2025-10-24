# Budget Tracker User Preferences System

A comprehensive user preference collection system that personalizes the budget tracking experience by gathering user-specific information before starting the agentic flow.

## 🎯 **Key Benefits**

- **Personalized Analysis**: Budget recommendations tailored to your specific needs
- **Currency Support**: Works with multiple currencies (INR, USD, EUR, GBP, CAD, AUD)
- **Risk-Adjusted Advice**: Recommendations based on your risk tolerance
- **Category Prioritization**: Focus on what matters most to you
- **Custom Rules**: Define your own budget constraints and rules
- **Persistent Settings**: Save preferences across sessions

## 🚀 **Quick Start**

### 1. **Basic Usage**

```python
from budget_preferences import BudgetPreferenceCollector, create_preference_prompt

# Create preference collector
collector = BudgetPreferenceCollector()

# Collect preferences interactively
preferences = collector.collect_preferences()

# Generate personalized prompt
prompt = create_preference_prompt(preferences)

# Save preferences for future use
collector.save_preferences()
```

### 2. **Load Existing Preferences**

```python
# Load previously saved preferences
if collector.load_preferences():
    print("Preferences loaded successfully")
    preferences = collector.preferences
else:
    print("No existing preferences, collecting new ones...")
    preferences = collector.collect_preferences()
```

### 3. **Integration with Cognitive Architecture**

```python
from personalized_main import PersonalizedBudgetCognitiveArchitecture

# Create personalized system
budget_system = PersonalizedBudgetCognitiveArchitecture()

# Setup user preferences
await budget_system.setup_user_preferences()

# Process budget requests with personalization
result = await budget_system.process_budget_request("I earn 50000 rupees per month")
```

## 📋 **Preference Categories**

### **1. Basic Information**
- **Currency**: INR, USD, EUR, GBP, CAD, AUD
- **Income Range**: Under 25K to Over 500K (or prefer not to say)

### **2. Analysis Preferences**
- **Detail Level**: 
  - Simple: Basic summaries and key metrics
  - Moderate: Detailed breakdowns with recommendations
  - Detailed: Comprehensive analysis with multiple perspectives
  - Comprehensive: Full financial health assessment with projections
- **Risk Tolerance**:
  - Conservative: Safe, traditional approaches
  - Moderate: Balanced risk-reward strategies
  - Aggressive: Higher risk, potentially higher reward
- **Analysis Frequency**: Weekly, Monthly, Quarterly

### **3. Budget Category Priorities**
- **Priority Categories** (up to 5): Housing, Food, Transportation, Healthcare, Utilities, Savings, Debt Payment, Entertainment, Shopping, Education, Insurance, Personal Care, Travel, Gifts, Charity
- **Flexible Categories**: Categories that can be easily adjusted for budget optimization

### **4. Financial Goals & Constraints**
- **Savings Goal**: Target savings rate (5-50% of income)
- **Emergency Fund**: Target months of expenses (3-12 months)
- **Debt Priority**: Whether to prioritize debt repayment

### **5. Communication Preferences**
- **Notification Frequency**: Daily, Weekly, Monthly, Only when issues
- **Preferred Format**: Text, Table, Chart, Detailed Report
- **Language**: English (extensible for other languages)

### **6. Advanced Features**
- **Investment Advice**: Include/exclude investment recommendations
- **Tax Considerations**: Include/exclude tax planning advice
- **Retirement Planning**: Include/exclude retirement planning

### **7. Custom Rules**
- User-defined budget constraints
- Examples:
  - "Never spend more than 30% on housing"
  - "Always save 20% before spending"
  - "Limit dining out to 2 times per week"

## 🔧 **Advanced Usage**

### **Custom Preference Creation**

```python
from budget_preferences import BudgetPreferences, CurrencyType, DetailLevel, RiskTolerance

# Create custom preferences programmatically
custom_preferences = BudgetPreferences(
    currency=CurrencyType.USD,
    detail_level=DetailLevel.DETAILED,
    risk_tolerance=RiskTolerance.CONSERVATIVE,
    savings_goal_percentage=25.0,
    priority_categories=["housing", "savings", "healthcare"],
    flexible_categories=["entertainment", "shopping"],
    custom_budget_rules=[
        "Never spend more than 30% on housing",
        "Always maintain 6-month emergency fund"
    ]
)

# Generate prompt from custom preferences
prompt = create_preference_prompt(custom_preferences)
```

### **Preference Validation**

```python
# Validate preferences
def validate_preferences(preferences):
    if preferences.savings_goal_percentage < 5 or preferences.savings_goal_percentage > 50:
        raise ValueError("Savings goal must be between 5% and 50%")
    
    if preferences.emergency_fund_months < 3 or preferences.emergency_fund_months > 12:
        raise ValueError("Emergency fund must be between 3 and 12 months")
    
    if len(preferences.priority_categories) > 5:
        raise ValueError("Cannot have more than 5 priority categories")
    
    return True
```

## 📊 **Generated Personalized Prompts**

The system generates comprehensive prompts that include:

```
You are a personalized budget analysis assistant with the following user preferences:

BASIC INFORMATION:
- Currency: INR
- Income Range: 50000-100000
- Detail Level: Moderate
- Risk Tolerance: Moderate

BUDGET PRIORITIES:
- Priority Categories: housing, food, savings
- Flexible Categories: entertainment, shopping
- Target Savings Rate: 20.0%
- Emergency Fund Goal: 6 months of expenses

COMMUNICATION STYLE:
- Analysis Frequency: monthly
- Preferred Format: Text
- Notification Frequency: Weekly

CUSTOM RULES:
- Never spend more than 30% on housing
- Always save 20% before spending

ANALYSIS GUIDELINES:
1. Always consider the user's risk tolerance (moderate) when making recommendations
2. Prioritize the user's specified categories: housing, food, savings
3. Provide analysis at the moderate level of detail
4. Use INR as the currency for all calculations
5. Aim for 20.0% savings rate in recommendations
6. Consider 6-month emergency fund as a goal
7. Format responses according to text preference
8. Focus on actionable advice that aligns with the user's financial goals
```

## 🎨 **Integration Examples**

### **1. With Gemini Flash 2.0**

```python
# Enhanced perception with preferences
enhanced_input = f"""
User Input: {user_input}

User Context:
- Currency: {preferences.currency.value}
- Income Range: {preferences.monthly_income_range}
- Priority Categories: {', '.join(preferences.priority_categories)}
- Savings Goal: {preferences.savings_goal_percentage}%
- Risk Tolerance: {preferences.risk_tolerance.value}

Please analyze this budget request considering the user's preferences.
"""

perception_result = perception.process_input(enhanced_input)
```

### **2. With Memory Layer**

```python
# Store preferences in memory
memory.store(
    f"User preferences: {preferences.currency.value} currency, "
    f"{preferences.detail_level.value} detail level, "
    f"{preferences.savings_goal_percentage}% savings goal",
    "preference",
    0.9,
    ["user_preferences", "personalization"]
)
```

### **3. With Decision Layer**

```python
# Personalized decision context
decision_context = BudgetDecisionContext(
    current_goal=f"Process budget request with user preferences",
    constraints=[
        f"Consider {preferences.risk_tolerance.value} risk tolerance",
        f"Prioritize {', '.join(preferences.priority_categories)}",
        f"Aim for {preferences.savings_goal_percentage}% savings rate"
    ],
    preferences={
        "currency": preferences.currency.value,
        "detail_level": preferences.detail_level.value,
        "priority_categories": preferences.priority_categories
    },
    risk_tolerance=risk_tolerance_value
)
```

## 🔄 **Workflow Integration**

### **Complete Personalized Workflow**

```python
async def personalized_budget_workflow():
    # 1. Setup preferences
    collector = BudgetPreferenceCollector()
    if not collector.load_preferences():
        preferences = collector.collect_preferences()
        collector.save_preferences()
    
    # 2. Create personalized system
    budget_system = PersonalizedBudgetCognitiveArchitecture()
    await budget_system.setup_user_preferences()
    
    # 3. Process requests with personalization
    while True:
        user_input = input("Enter budget request (or 'quit'): ")
        if user_input.lower() == 'quit':
            break
        
        result = await budget_system.process_budget_request(user_input)
        print(f"Personalized Response: {result['summary']}")
```

## 📁 **File Structure**

```
code/
├── budget_preferences.py          # Main preference system
├── personalized_main.py          # Enhanced main with preferences
├── demo_preferences.py           # Demo script
├── budget_preferences.json       # Saved preferences (auto-generated)
└── README_PREFERENCES.md         # This documentation
```

## 🧪 **Testing**

### **Run Preference Demo**

```bash
uv run demo_preferences.py
```

### **Test Personalized System**

```bash
uv run personalized_main.py
```

### **Interactive Preference Collection**

```bash
uv run budget_preferences.py
```

## 💡 **Best Practices**

1. **Collect preferences early**: Set up preferences before starting budget analysis
2. **Save preferences**: Always save preferences for future sessions
3. **Validate inputs**: Ensure preference values are within valid ranges
4. **Update preferences**: Allow users to modify preferences over time
5. **Use in prompts**: Always include preferences in AI prompts for consistency
6. **Consider context**: Use preferences to enhance all cognitive layers

## 🔮 **Future Enhancements**

- **Machine Learning**: Learn preferences from user behavior
- **A/B Testing**: Test different preference combinations
- **Social Features**: Compare preferences with similar users
- **Templates**: Pre-defined preference templates for common scenarios
- **Analytics**: Track how preferences affect budget outcomes

## 🤝 **Contributing**

To add new preference categories:

1. Add new fields to `BudgetPreferences` dataclass
2. Update `BudgetPreferenceCollector` collection methods
3. Modify `create_preference_prompt` to include new preferences
4. Update integration examples and documentation

## 📞 **Support**

For questions or issues with the preference system:

1. Check the demo scripts for usage examples
2. Review the generated prompts for personalization
3. Test with different preference combinations
4. Ensure proper integration with cognitive layers

---

**The preference system transforms generic budget advice into personalized financial guidance tailored to each user's unique situation and goals!** 🎯
