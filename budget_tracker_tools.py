from mcp.server.fastmcp import FastMCP
from mcp.types import TextContent
import json
# import re  # Removed unused import

mcp = FastMCP("BudgetTracker")


@mcp.tool()
def input_income(income_sources: str) -> TextContent:
    """Input and categorize monthly income sources"""
    try:
        # Parse income sources (simple format: "salary: 5000, freelance: 1000")
        income_data = {}
        total_income = 0

        # Split by commas and parse each source
        sources = [s.strip() for s in income_sources.split(",")]
        for source in sources:
            if ":" in source:
                name, amount = source.split(":", 1)
                name = name.strip()
                amount = float(amount.strip())
                income_data[name] = amount
                total_income += amount

        return TextContent(
            type="text",
            text=json.dumps(
                {
                    "income_sources": income_data,
                    "total_income": total_income,
                    "status": "success",
                }
            ),
        )

    except Exception as e:
        return TextContent(
            type="text", text=json.dumps({"error": str(e), "status": "error"})
        )


@mcp.tool()
def categorize_expenses(expense_list: str) -> TextContent:
    """Categorize expenses into standard budget categories"""
    try:
        # Standard budget categories
        categories = {
            "Housing": ["rent", "mortgage", "utilities", "insurance", "maintenance"],
            "Food": ["groceries", "restaurants", "dining", "food", "meals"],
            "Transportation": [
                "gas",
                "car",
                "bus",
                "train",
                "uber",
                "lyft",
                "transport",
            ],
            "Healthcare": ["medical", "doctor", "pharmacy", "health", "insurance"],
            "Entertainment": ["movies", "games", "subscriptions", "hobbies", "fun"],
            "Savings": ["savings", "emergency", "retirement", "investment"],
            "Other": [],
        }

        # Parse expenses (format: "rent: 1200, groceries: 400, gas: 200")
        expenses = {}
        uncategorized = []

        expense_items = [item.strip() for item in expense_list.split(",")]
        for item in expense_items:
            if ":" in item:
                name, amount = item.split(":", 1)
                name = name.strip().lower()
                amount = float(amount.strip())

                # Find appropriate category
                categorized = False
                for category, keywords in categories.items():
                    if any(keyword in name for keyword in keywords):
                        if category not in expenses:
                            expenses[category] = []
                        expenses[category].append({"name": name, "amount": amount})
                        categorized = True
                        break

                if not categorized:
                    uncategorized.append({"name": name, "amount": amount})

        # Add uncategorized items to "Other"
        if uncategorized:
            expenses["Other"] = uncategorized

        category_totals = {}
        for category, items in expenses.items():
            total = sum(item["amount"] for item in items)
            category_totals[category] = total

        return TextContent(
            type="text",
            text=json.dumps(
                {
                    "categorized_expenses": expenses,
                    "category_totals": category_totals,
                    "status": "success",
                }
            ),
        )

    except Exception as e:
        return TextContent(
            type="text", text=json.dumps({"error": str(e), "status": "error"})
        )


@mcp.tool()
def calculate_totals(expenses: str) -> TextContent:
    """Calculate total expenses and category breakdown"""
    try:
        expense_data = json.loads(expenses)
        category_totals = expense_data["category_totals"]

        total_expenses = sum(category_totals.values())

        # Calculate percentages
        percentages = {}
        for category, amount in category_totals.items():
            if total_expenses > 0:
                percentages[category] = (amount / total_expenses) * 100
            else:
                percentages[category] = 0

        return TextContent(
            type="text",
            text=json.dumps(
                {
                    "total_expenses": total_expenses,
                    "category_totals": category_totals,
                    "percentages": percentages,
                    "status": "success",
                }
            ),
        )

    except Exception as e:
        return TextContent(
            type="text", text=json.dumps({"error": str(e), "status": "error"})
        )


@mcp.tool()
def calculate_savings(income: float, expenses: float) -> TextContent:
    """Calculate savings amount and rate"""
    try:
        savings_amount = income - expenses
        savings_rate = (savings_amount / income) * 100 if income > 0 else 0

        # Determine savings status
        if savings_amount > 0:
            status = "positive"
            message = f"Great! You're saving Rs{savings_amount:,.2f} per month ({savings_rate:.1f}% of income)"
        elif savings_amount == 0:
            status = "break_even"
            message = "You're breaking even - no savings this month"
        else:
            status = "negative"
            message = f"Warning: You're overspending by Rs{abs(savings_amount):,.2f} per month"

        return TextContent(
            type="text",
            text=json.dumps(
                {
                    "savings_amount": savings_amount,
                    "savings_rate": savings_rate,
                    "status": status,
                    "message": message,
                }
            ),
        )

    except Exception as e:
        return TextContent(
            type="text", text=json.dumps({"error": str(e), "status": "error"})
        )


@mcp.tool()
def compare_percentages(expenses: str, income: float) -> TextContent:
    """Compare expense percentages to recommended budget guidelines"""
    try:
        expense_data = json.loads(expenses)
        percentages = expense_data["percentages"]

        # Recommended budget percentages (50/30/20 rule + category guidelines)
        recommendations = {
            "Housing": {"recommended": 30, "max": 35},
            "Food": {"recommended": 15, "max": 20},
            "Transportation": {"recommended": 10, "max": 15},
            "Healthcare": {"recommended": 5, "max": 10},
            "Entertainment": {"recommended": 5, "max": 10},
            "Savings": {"recommended": 20, "max": 25},
            "Other": {"recommended": 15, "max": 20},
        }

        analysis = {}
        for category, percentage in percentages.items():
            if category in recommendations:
                rec = recommendations[category]["recommended"]
                max_rec = recommendations[category]["max"]

                if percentage <= rec:
                    status = "Good"
                elif percentage <= max_rec:
                    status = "Acceptable"
                else:
                    status = "Over Budget"

                analysis[category] = {
                    "actual": percentage,
                    "recommended": rec,
                    "max": max_rec,
                    "status": status,
                }

        return TextContent(
            type="text", text=json.dumps({"analysis": analysis, "status": "success"})
        )

    except Exception as e:
        return TextContent(
            type="text", text=json.dumps({"error": str(e), "status": "error"})
        )


@mcp.tool()
def suggest_adjustments(analysis: str) -> TextContent:
    """Suggest budget adjustments based on analysis"""
    try:
        analysis_data = json.loads(analysis)
        suggestions = []

        # Generate suggestions based on analysis
        for category, data in analysis_data["analysis"].items():
            actual = data["actual"]
            recommended = data["recommended"]
            max_rec = data["max"]

            if actual > max_rec:
                overspend = actual - max_rec
                suggestions.append(
                    {
                        "category": category,
                        "issue": f"Overspending by {overspend:.1f}%",
                        "suggestion": f"Reduce {category} expenses by Rs{overspend * 0.01 * analysis_data.get('income', 0):,.2f} per month",
                        "priority": "high",
                    }
                )
            elif actual > recommended:
                excess = actual - recommended
                suggestions.append(
                    {
                        "category": category,
                        "issue": f"Above recommended by {excess:.1f}%",
                        "suggestion": f"Consider reducing {category} expenses by Rs{excess * 0.01 * analysis_data.get('income', 0):,.2f} per month",
                        "priority": "medium",
                    }
                )
            elif actual < recommended * 0.5 and category == "Savings":
                suggestions.append(
                    {
                        "category": category,
                        "issue": "Low savings rate",
                        "suggestion": f"Increase savings to reach recommended {recommended}% of income",
                        "priority": "high",
                    }
                )

        return TextContent(
            type="text",
            text=json.dumps({"suggestions": suggestions, "status": "success"}),
        )

    except Exception as e:
        return TextContent(
            type="text", text=json.dumps({"error": str(e), "status": "error"})
        )


@mcp.tool()
def self_check_budget(reasoning_type: str, step: str, result: float) -> TextContent:
    """Perform internal verification of budget calculations"""
    try:
        checks = []
        issues = []

        # 1. Reasoning Type Validation
        valid_types = [
            "arithmetic",
            "percentage",
            "budget_analysis",
            "financial_planning",
        ]
        if reasoning_type.lower() in valid_types:
            checks.append(f"Valid reasoning type: {reasoning_type}")
        else:
            issues.append(f"Unknown reasoning type: {reasoning_type}")
            checks.append(f"Unknown reasoning type: {reasoning_type}")

        # 2. Financial Reasonableness Check
        if reasoning_type.lower() in ["arithmetic", "percentage", "budget_analysis"]:
            if result < 0 and "expense" not in step.lower():
                issues.append("Negative result for non-expense calculation")
                checks.append("Unexpected negative result")
            elif result > 100 and "percentage" in step.lower():
                issues.append("Percentage over 100%")
                checks.append("Percentage exceeds 100%")
            else:
                checks.append("Result within reasonable range")

        # 3. Step-Result Consistency
        if "=" in step:
            checks.append("Step contains equality")
        else:
            checks.append("Step format unclear")

        # 4. Budget Logic Check
        if "savings" in step.lower() and result < 0:
            issues.append("Negative savings indicates overspending")
            checks.append("Overspending detected")
        elif "percentage" in step.lower() and 0 <= result <= 100:
            checks.append("Valid percentage range")

        return TextContent(
            type="text", text=f"Self-check {'passed' if not issues else 'found issues'}"
        )

    except Exception as e:
        return TextContent(type="text", text=f"Error: {str(e)}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()
    else:
        mcp.run(transport="stdio")
