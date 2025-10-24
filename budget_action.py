"""
Budget Tracker Action Layer - Execution and feedback system
This layer handles the execution of budget decisions, monitoring results, and providing feedback
to other layers. Integrates with MCP tools for budget operations.
"""

import json
import subprocess
import os
import time
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from enum import Enum
import threading
import queue
from pydantic import BaseModel, Field, validator, ConfigDict


class BudgetActionStatus(Enum):
    """Status of budget action execution"""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BudgetActionType(Enum):
    """Types of budget actions that can be executed"""

    INCOME_PROCESSING = "income_processing"
    EXPENSE_CATEGORIZATION = "expense_categorization"
    CALCULATION = "calculation"
    ANALYSIS = "analysis"
    RECOMMENDATION = "recommendation"
    REPORT_GENERATION = "report_generation"
    MCP_TOOL_CALL = "mcp_tool_call"


class BudgetActionResult(BaseModel):
    """Result of budget action execution with Pydantic validation"""

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid"
    )

    action_id: str = Field(description="Unique identifier for the action")
    status: BudgetActionStatus = Field(description="Current status of the action")
    output: Any = Field(default=None, description="Output from the action execution")
    error_message: Optional[str] = Field(default=None, description="Error message if action failed")
    execution_time: float = Field(ge=0.0, description="Time taken to execute the action in seconds")
    timestamp: datetime = Field(default_factory=datetime.now, description="When the action was executed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata about the execution")
    financial_data: Dict[str, Any] = Field(default_factory=dict, description="Budget-specific financial data")

    @validator('execution_time')
    def validate_execution_time(cls, v):
        if v < 0:
            raise ValueError('Execution time cannot be negative')
        return v


class BudgetActionExecution(BaseModel):
    """Represents a budget action being executed with Pydantic validation"""

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid"
    )

    action_id: str = Field(description="Unique identifier for the action")
    action_type: BudgetActionType = Field(description="Type of action to execute")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters for the action")
    start_time: datetime = Field(default_factory=datetime.now, description="When the execution started")
    status: BudgetActionStatus = Field(default=BudgetActionStatus.PENDING, description="Current status")
    result: Optional[BudgetActionResult] = Field(default=None, description="Result of the execution")
    progress: float = Field(default=0.0, ge=0.0, le=1.0, description="Progress from 0.0 to 1.0")

    @validator('progress')
    def validate_progress(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError('Progress must be between 0.0 and 1.0')
        return v


class BudgetActionLayer:
    """
    Budget-specific action layer that executes decisions and provides feedback
    Handles different types of budget actions and monitors their execution
    """

    def __init__(self):
        self.execution_queue = queue.Queue()
        self.active_executions: Dict[str, BudgetActionExecution] = {}
        self.execution_history: List[BudgetActionResult] = []
        self.action_handlers: Dict[BudgetActionType, Callable] = {}

        # Initialize action handlers
        self._initialize_budget_action_handlers()

        # Start execution thread
        self.execution_thread = threading.Thread(
            target=self._execution_worker, daemon=True
        )
        self.execution_thread.start()

    def execute_action(
        self, action_id: str, action_type: BudgetActionType, parameters: Dict[str, Any]
    ) -> str:
        """
        Execute a budget action asynchronously

        Args:
            action_id: Unique identifier for the action
            action_type: Type of budget action to execute
            parameters: Parameters for the action

        Returns:
            Action ID for tracking
        """
        execution = BudgetActionExecution(
            action_id=action_id,
            action_type=action_type,
            parameters=parameters,
            start_time=datetime.now(),
        )

        self.active_executions[action_id] = execution
        self.execution_queue.put(execution)

        return action_id

    def execute_action_sync(
        self, action_id: str, action_type: BudgetActionType, parameters: Dict[str, Any]
    ) -> BudgetActionResult:
        """
        Execute a budget action synchronously

        Args:
            action_id: Unique identifier for the action
            action_type: Type of budget action to execute
            parameters: Parameters for the action

        Returns:
            BudgetActionResult with execution details
        """
        start_time = time.time()

        try:
            # Get the appropriate handler
            handler = self.action_handlers.get(action_type)
            if not handler:
                raise ValueError(f"No handler for budget action type: {action_type}")

            # Execute the action
            output = handler(parameters)

            execution_time = time.time() - start_time

            result = BudgetActionResult(
                action_id=action_id,
                status=BudgetActionStatus.COMPLETED,
                output=output,
                error_message=None,
                execution_time=execution_time,
                timestamp=datetime.now(),
                financial_data=self._extract_financial_data(output, action_type),
            )

        except Exception as e:
            execution_time = time.time() - start_time

            result = BudgetActionResult(
                action_id=action_id,
                status=BudgetActionStatus.FAILED,
                output=None,
                error_message=str(e),
                execution_time=execution_time,
                timestamp=datetime.now(),
            )

        # Store result
        self.execution_history.append(result)

        return result

    def get_action_status(self, action_id: str) -> Optional[BudgetActionExecution]:
        """Get the current status of a budget action"""
        return self.active_executions.get(action_id)

    def get_action_result(self, action_id: str) -> Optional[BudgetActionResult]:
        """Get the result of a completed budget action"""
        for result in self.execution_history:
            if result.action_id == action_id:
                return result
        return None

    def cancel_action(self, action_id: str) -> bool:
        """Cancel a pending or running budget action"""
        if action_id in self.active_executions:
            execution = self.active_executions[action_id]
            if execution.status in [
                BudgetActionStatus.PENDING,
                BudgetActionStatus.RUNNING,
            ]:
                execution.status = BudgetActionStatus.CANCELLED
                return True
        return False

    def get_budget_execution_summary(self) -> Dict[str, Any]:
        """Get summary of budget action executions"""
        total_executions = len(self.execution_history)
        successful_executions = len(
            [
                r
                for r in self.execution_history
                if r.status == BudgetActionStatus.COMPLETED
            ]
        )

        return {
            "total_executions": total_executions,
            "successful_executions": successful_executions,
            "success_rate": successful_executions / total_executions
            if total_executions > 0
            else 0,
            "active_executions": len(self.active_executions),
            "average_execution_time": self._calculate_average_execution_time(),
            "budget_action_type_distribution": self._get_budget_action_type_distribution(),
            "recent_financial_data": self._get_recent_financial_data(),
        }

    def _initialize_budget_action_handlers(self):
        """Initialize handlers for different budget action types"""
        self.action_handlers = {
            BudgetActionType.INCOME_PROCESSING: self._handle_income_processing,
            BudgetActionType.EXPENSE_CATEGORIZATION: self._handle_expense_categorization,
            BudgetActionType.CALCULATION: self._handle_calculation,
            BudgetActionType.ANALYSIS: self._handle_analysis,
            BudgetActionType.RECOMMENDATION: self._handle_recommendation,
            BudgetActionType.REPORT_GENERATION: self._handle_report_generation,
            BudgetActionType.MCP_TOOL_CALL: self._handle_mcp_tool_call,
        }

    def _execution_worker(self):
        """Worker thread that processes the execution queue"""
        while True:
            try:
                execution = self.execution_queue.get(timeout=1)
                if execution.status == BudgetActionStatus.CANCELLED:
                    self.execution_queue.task_done()
                    continue

                execution.status = BudgetActionStatus.RUNNING

                # Execute the action
                result = self.execute_action_sync(
                    execution.action_id, execution.action_type, execution.parameters
                )

                execution.result = result
                execution.status = result.status

                # Remove from active executions
                if execution.action_id in self.active_executions:
                    del self.active_executions[execution.action_id]

                self.execution_queue.task_done()

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error in budget execution worker: {e}")
                self.execution_queue.task_done()

    def _handle_income_processing(self, parameters: Dict[str, Any]) -> Any:
        """Handle income processing actions"""
        income_sources = parameters.get("income_sources", "")

        # Parse income sources (simple format: "salary: 5000, freelance: 1000")
        income_data = {}
        total_income = 0

        sources = [s.strip() for s in income_sources.split(",")]
        for source in sources:
            if ":" in source:
                name, amount = source.split(":", 1)
                name = name.strip()
                amount = float(amount.strip())
                income_data[name] = amount
                total_income += amount

        return {
            "income_sources": income_data,
            "total_income": total_income,
            "status": "success",
        }

    def _handle_expense_categorization(self, parameters: Dict[str, Any]) -> Any:
        """Handle expense categorization actions"""
        expense_list = parameters.get("expense_list", "")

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

        expenses = {}
        uncategorized = []

        expense_items = [item.strip() for item in expense_list.split(",")]
        for item in expense_items:
            if ":" in item:
                name, amount = item.split(":", 1)
                name = name.strip().lower()
                amount = float(amount.strip())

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

        if uncategorized:
            expenses["Other"] = uncategorized

        category_totals = {}
        for category, items in expenses.items():
            total = sum(item["amount"] for item in items)
            category_totals[category] = total

        return {
            "categorized_expenses": expenses,
            "category_totals": category_totals,
            "status": "success",
        }

    def _handle_calculation(self, parameters: Dict[str, Any]) -> Any:
        """Handle budget calculation actions"""
        calculation_type = parameters.get("calculation_type", "totals")

        if calculation_type == "totals":
            expenses = parameters.get("expenses", {})
            category_totals = expenses.get("category_totals", {})
            total_expenses = sum(category_totals.values())

            percentages = {}
            for category, amount in category_totals.items():
                if total_expenses > 0:
                    percentages[category] = (amount / total_expenses) * 100
                else:
                    percentages[category] = 0

            return {
                "total_expenses": total_expenses,
                "category_totals": category_totals,
                "percentages": percentages,
                "status": "success",
            }

        elif calculation_type == "savings":
            income = parameters.get("income", 0)
            expenses = parameters.get("expenses", 0)

            savings_amount = income - expenses
            savings_rate = (savings_amount / income) * 100 if income > 0 else 0

            if savings_amount > 0:
                status = "positive"
                message = f"Great! You're saving Rs{savings_amount:,.2f} per month ({savings_rate:.1f}% of income)"
            elif savings_amount == 0:
                status = "break_even"
                message = "You're breaking even - no savings this month"
            else:
                status = "negative"
                message = f"Warning: You're overspending by Rs{abs(savings_amount):,.2f} per month"

            return {
                "savings_amount": savings_amount,
                "savings_rate": savings_rate,
                "status": status,
                "message": message,
            }

        return {"error": "Unknown calculation type"}

    def _handle_analysis(self, parameters: Dict[str, Any]) -> Any:
        """Handle budget analysis actions"""
        analysis_type = parameters.get("analysis_type", "percentage_comparison")

        if analysis_type == "percentage_comparison":
            expenses = parameters.get("expenses", {})
            percentages = expenses.get("percentages", {})
            income = parameters.get("income", 0)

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

            return {"analysis": analysis, "status": "success"}

        return {"error": "Unknown analysis type"}

    def _handle_recommendation(self, parameters: Dict[str, Any]) -> Any:
        """Handle budget recommendation actions"""
        analysis = parameters.get("analysis", {})
        suggestions = []

        for category, data in analysis.get("analysis", {}).items():
            actual = data["actual"]
            recommended = data["recommended"]
            max_rec = data["max"]

            if actual > max_rec:
                overspend = actual - max_rec
                suggestions.append(
                    {
                        "category": category,
                        "issue": f"Overspending by {overspend:.1f}%",
                        "suggestion": f"Reduce {category} expenses by Rs{overspend * 0.01 * analysis.get('income', 0):,.2f} per month",
                        "priority": "high",
                    }
                )
            elif actual > recommended:
                excess = actual - recommended
                suggestions.append(
                    {
                        "category": category,
                        "issue": f"Above recommended by {excess:.1f}%",
                        "suggestion": f"Consider reducing {category} expenses by Rs{excess * 0.01 * analysis.get('income', 0):,.2f} per month",
                        "priority": "medium",
                    }
                )

        return {"suggestions": suggestions, "status": "success"}

    def _handle_report_generation(self, parameters: Dict[str, Any]) -> Any:
        """Handle budget report generation"""
        report_type = parameters.get("report_type", "summary")
        data = parameters.get("data", {})

        if report_type == "summary":
            report = {
                "title": "Budget Analysis Summary",
                "timestamp": datetime.now().isoformat(),
                "data": data,
                "status": "success",
            }
            return report

        return {"error": "Unknown report type"}

    def _handle_mcp_tool_call(self, parameters: Dict[str, Any]) -> Any:
        """Handle MCP tool calls for budget operations"""
        tool_name = parameters.get("tool_name", "")
        tool_args = parameters.get("tool_args", {})

        # This would integrate with the actual MCP tools
        # For now, return a mock response
        return {
            "tool_name": tool_name,
            "tool_args": tool_args,
            "status": "mcp_call_simulated",
            "message": f"Called MCP tool {tool_name} with args {tool_args}",
        }

    def _extract_financial_data(
        self, output: Any, action_type: BudgetActionType
    ) -> Dict[str, Any]:
        """Extract financial data from action output"""
        if not isinstance(output, dict):
            return {}

        financial_data = {}

        if action_type == BudgetActionType.INCOME_PROCESSING:
            financial_data = {
                "income_sources": output.get("income_sources", {}),
                "total_income": output.get("total_income", 0),
            }
        elif action_type == BudgetActionType.EXPENSE_CATEGORIZATION:
            financial_data = {
                "categorized_expenses": output.get("categorized_expenses", {}),
                "category_totals": output.get("category_totals", {}),
            }
        elif action_type == BudgetActionType.CALCULATION:
            if "savings_amount" in output:
                financial_data = {
                    "savings_amount": output.get("savings_amount", 0),
                    "savings_rate": output.get("savings_rate", 0),
                }
            else:
                financial_data = {
                    "total_expenses": output.get("total_expenses", 0),
                    "percentages": output.get("percentages", {}),
                }

        return financial_data

    def _calculate_average_execution_time(self) -> float:
        """Calculate average execution time"""
        if not self.execution_history:
            return 0.0

        total_time = sum(r.execution_time for r in self.execution_history)
        return total_time / len(self.execution_history)

    def _get_budget_action_type_distribution(self) -> Dict[str, int]:
        """Get distribution of budget action types"""
        distribution = {}
        for result in self.execution_history:
            # This would need to be stored in the result for proper tracking
            # For now, return empty dict
            pass
        return distribution

    def _get_recent_financial_data(self) -> Dict[str, Any]:
        """Get recent financial data from execution history"""
        recent_results = self.execution_history[-5:] if self.execution_history else []

        financial_summary = {}
        for result in recent_results:
            if result.financial_data:
                financial_summary.update(result.financial_data)

        return financial_summary


# Example usage and testing
if __name__ == "__main__":
    action_layer = BudgetActionLayer()

    print("=== Budget Action Layer Testing ===")

    # Test income processing
    result1 = action_layer.execute_action_sync(
        "test_1",
        BudgetActionType.INCOME_PROCESSING,
        {"income_sources": "salary: 45000, freelance: 5000"},
    )

    print(f"\nIncome Processing Result:")
    print(f"Status: {result1.status.value}")
    print(f"Execution time: {result1.execution_time:.2f}s")
    if result1.output:
        print(f"Output: {result1.output}")
        print(f"Financial data: {result1.financial_data}")

    # Test expense categorization
    result2 = action_layer.execute_action_sync(
        "test_2",
        BudgetActionType.EXPENSE_CATEGORIZATION,
        {"expense_list": "rent: 15000, groceries: 8000, gas: 3000"},
    )

    print(f"\nExpense Categorization Result:")
    print(f"Status: {result2.status.value}")
    print(f"Output: {result2.output}")

    # Test calculation
    result3 = action_layer.execute_action_sync(
        "test_3",
        BudgetActionType.CALCULATION,
        {"calculation_type": "savings", "income": 50000, "expenses": 30000},
    )

    print(f"\nSavings Calculation Result:")
    print(f"Status: {result3.status.value}")
    print(f"Output: {result3.output}")

    # Get execution summary
    summary = action_layer.get_budget_execution_summary()
    print(f"\nBudget Execution Summary:")
    print(f"Total executions: {summary['total_executions']}")
    print(f"Success rate: {summary['success_rate']:.2f}")
    print(f"Average execution time: {summary['average_execution_time']:.2f}s")
    print(f"Recent financial data: {summary['recent_financial_data']}")
