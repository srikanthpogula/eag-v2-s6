# Budget Analysis Tool - Complete Usage Guide

## 🚀 Quick Start

### 1. **Interactive Budget Analysis (Recommended)**
```bash
cd code
uv run interactive_budget_demo.py
```
This gives you a **conversational interface** where you can:
- Enter income and expenses naturally
- Ask budget questions
- Get detailed analysis with your preferences

### 2. **Batch Analysis (For Multiple Requests)**
```bash
cd code
uv run personalized_main.py
```
This processes **5 predefined test requests** to demonstrate the system.

### 3. **Simple Testing**
```bash
cd code
uv run simple_main.py
```
This tests the **core cognitive architecture** without MCP integration.

## 📊 How to Get Detailed Analysis

### **Your Current Settings:**
- **Currency**: INR
- **Detail Level**: Comprehensive (most detailed)
- **Risk Tolerance**: Aggressive
- **Savings Goal**: 40%
- **Format**: Detailed Report
- **Advanced Features**: Investment advice, tax considerations, retirement planning

### **Example Analysis Workflow:**

#### **Step 1: Input Your Income**
```
💬 Your budget input: I earn 75,000 rupees per month from salary and 15,000 from freelance work
```

#### **Step 2: Input Your Expenses**
```
💬 Your budget input: My monthly expenses are rent: 30,000, groceries: 12,000, transport: 8,000, entertainment: 5,000, utilities: 3,000
```

#### **Step 3: Request Analysis**
```
💬 Your budget input: Can you analyze my budget and tell me how much I'm saving?
```

#### **Step 4: Get Recommendations**
```
💬 Your budget input: Suggest ways to improve my budget and increase savings
```

## 🎯 What You Get

### **Comprehensive Analysis Includes:**
1. **Income Analysis**: Total income calculation and categorization
2. **Expense Breakdown**: Detailed expense categorization and percentages
3. **Savings Calculation**: Current savings rate vs. your 40% goal
4. **Budget Comparison**: Your spending vs. recommended guidelines
5. **Risk Assessment**: Based on your aggressive risk tolerance
6. **Investment Advice**: Since you have it enabled
7. **Tax Considerations**: Since you have it enabled
8. **Retirement Planning**: Since you have it enabled

### **Personalized Features:**
- **Currency**: All amounts in INR
- **Priority Categories**: Housing, food, savings get special attention
- **Flexible Categories**: Entertainment, shopping can be adjusted
- **Risk Profile**: Aggressive recommendations for higher returns
- **Format**: Detailed reports with comprehensive information

## 🔧 Customizing Your Experience

### **Change Preferences:**
```bash
cd code
uv run collect_preferences.py
```
This will ask you to update your preferences and save them.

### **View Current Preferences:**
```bash
cd code
uv run demo_preferences.py
```
This shows your current settings and generates a personalized prompt.

## 📈 Advanced Usage

### **For Developers:**
- All models use **Pydantic validation**
- **Type-safe** data handling
- **Automatic serialization** to JSON
- **Comprehensive error handling**

### **For Financial Advisors:**
- **Client-specific preferences** can be saved
- **Risk tolerance** automatically considered
- **Comprehensive reporting** with all details
- **Investment and tax advice** integration

## 🛠️ Troubleshooting

### **If MCP Tools Don't Work:**
- Use `simple_main.py` for basic analysis
- The system works without MCP integration
- All cognitive layers function independently

### **If Preferences Don't Load:**
- Run `collect_preferences.py` to create new preferences
- Check that `budget_preferences.json` exists in the code directory

### **If Analysis Seems Basic:**
- Ensure your detail level is set to "comprehensive"
- Check that advanced features are enabled
- Use the interactive demo for best results

## 🎉 Next Steps

1. **Try the Interactive Demo**: `uv run interactive_budget_demo.py`
2. **Input Your Real Data**: Enter your actual income and expenses
3. **Ask Specific Questions**: Get personalized advice
4. **Save Results**: The system learns from your interactions
5. **Adjust Preferences**: Modify settings as needed

The system is now **production-ready** with Pydantic validation, comprehensive analysis, and personalized recommendations!
