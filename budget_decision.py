"""
Budget Tracker Decision Layer - Intelligent decision-making and planning
This layer handles budget-related reasoning, planning, goal setting, and action selection
based on perception results and financial memory.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from enum import Enum
import random
from pydantic import BaseModel, Field, validator, ConfigDict


class BudgetDecisionType(Enum):
    """Types of budget decisions the system can make"""
    IMMEDIATE = "immediate"      # Quick budget calculations
    PLANNED = "planned"          # Multi-step budget analysis
    STRATEGIC = "strategic"      # Long-term financial planning
    ADAPTIVE = "adaptive"        # Learning and adaptation decisions


class BudgetPriority(Enum):
    """Priority levels for budget decisions"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class BudgetDecisionContext(BaseModel):
    """Context for budget decision making with Pydantic validation"""

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid"
    )

    current_goal: Optional[str] = Field(default=None, description="Current financial goal")
    available_resources: Dict[str, Any] = Field(default_factory=dict, description="Available resources and data")
    constraints: List[str] = Field(default_factory=list, description="Constraints for decision making")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    risk_tolerance: float = Field(ge=0.0, le=1.0, description="Risk tolerance between 0.0 and 1.0")
    budget_data: Dict[str, Any] = Field(default_factory=dict, description="Current budget information")

    @validator('risk_tolerance')
    def validate_risk_tolerance(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError('Risk tolerance must be between 0.0 and 1.0')
        return v


class BudgetActionOption(BaseModel):
    """A possible budget action the system can take with Pydantic validation"""

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid"
    )

    action_id: str = Field(description="Unique identifier for the action")
    description: str = Field(description="Human-readable description of the action")
    expected_outcome: str = Field(description="Expected outcome of the action")
    success_probability: float = Field(ge=0.0, le=1.0, description="Probability of success")
    resource_cost: Dict[str, float] = Field(default_factory=dict, description="Cost of resources required")
    time_estimate: int = Field(ge=0, description="Estimated time in minutes")
    priority: BudgetPriority = Field(default=BudgetPriority.MEDIUM, description="Priority level")
    prerequisites: List[str] = Field(default_factory=list, description="Action prerequisites")
    budget_impact: Dict[str, Any] = Field(default_factory=dict, description="Budget-specific impact")

    @validator('success_probability')
    def validate_success_probability(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError('Success probability must be between 0.0 and 1.0')
        return v


class BudgetDecision(BaseModel):
    """A budget decision made by the system with Pydantic validation"""

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid"
    )

    decision_id: str = Field(description="Unique identifier for the decision")
    decision_type: BudgetDecisionType = Field(description="Type of decision made")
    selected_action: BudgetActionOption = Field(description="The action selected")
    reasoning: str = Field(description="Reasoning behind the decision")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in the decision")
    alternatives_considered: List[BudgetActionOption] = Field(default_factory=list, description="Alternative actions considered")
    timestamp: datetime = Field(default_factory=datetime.now, description="When the decision was made")
    context: BudgetDecisionContext = Field(description="Context used for the decision")
    financial_implications: Dict[str, Any] = Field(default_factory=dict, description="Financial implications of the decision")

    @validator('confidence')
    def validate_confidence(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError('Confidence must be between 0.0 and 1.0')
        return v


class BudgetDecisionLayer:
    """
    Budget-specific decision layer that processes information and makes intelligent decisions
    Combines perception results with budget memory to plan and select actions
    """
    
    def __init__(self):
        self.decision_history: List[BudgetDecision] = []
        self.current_goals: List[str] = []
        self.decision_rules: Dict[str, Any] = {}
        self.learning_data: Dict[str, List[float]] = {}  # For adaptive learning
        
        # Initialize with budget-specific decision rules
        self._initialize_budget_rules()
    
    def make_decision(self, perception_result, memory_context: List[Any], 
                     context: BudgetDecisionContext) -> BudgetDecision:
        """
        Make a budget decision based on perception, memory, and context
        
        Args:
            perception_result: Result from perception layer
            memory_context: Relevant memories from memory layer
            context: Current budget decision context
            
        Returns:
            BudgetDecision object with selected action and reasoning
        """
        # Generate possible budget actions
        action_options = self._generate_budget_action_options(perception_result, memory_context, context)
        
        # Evaluate and rank actions
        ranked_actions = self._evaluate_budget_actions(action_options, context)
        
        # Select best action
        selected_action = ranked_actions[0] if ranked_actions else None
        
        if not selected_action:
            # Fallback action
            selected_action = self._create_fallback_action(perception_result)
        
        # Determine decision type
        decision_type = self._determine_budget_decision_type(selected_action, context)
        
        # Generate reasoning
        reasoning = self._generate_budget_reasoning(selected_action, ranked_actions, context)
        
        # Calculate confidence
        confidence = self._calculate_budget_confidence(selected_action, context)
        
        # Calculate financial implications
        financial_implications = self._calculate_financial_implications(selected_action, context)
        
        # Create decision
        decision = BudgetDecision(
            decision_id=self._generate_decision_id(),
            decision_type=decision_type,
            selected_action=selected_action,
            reasoning=reasoning,
            confidence=confidence,
            alternatives_considered=ranked_actions[1:5],  # Top alternatives
            timestamp=datetime.now(),
            context=context,
            financial_implications=financial_implications
        )
        
        # Store decision
        self.decision_history.append(decision)
        
        # Update learning data
        self._update_learning_data(decision)
        
        return decision
    
    def plan_budget_analysis(self, goal: str, context: BudgetDecisionContext) -> List[BudgetActionOption]:
        """
        Create a multi-step plan for budget analysis
        
        Args:
            goal: The budget analysis goal
            context: Current context
            
        Returns:
            List of action options forming a budget analysis plan
        """
        plan = []
        
        if "income" in goal.lower():
            plan = [
                BudgetActionOption(
                    action_id="input_income",
                    description="Process income sources",
                    expected_outcome="Income categorized",
                    success_probability=0.9,
                    resource_cost={},
                    time_estimate=5,
                    priority=BudgetPriority.HIGH
                ),
                BudgetActionOption(
                    action_id="calculate_income_totals",
                    description="Calculate total income",
                    expected_outcome="Total income calculated",
                    success_probability=0.9,
                    resource_cost={},
                    time_estimate=3,
                    priority=BudgetPriority.HIGH
                )
            ]
        elif "expense" in goal.lower():
            plan = [
                BudgetActionOption(
                    action_id="categorize_expenses",
                    description="Categorize expenses",
                    expected_outcome="Expenses categorized",
                    success_probability=0.8,
                    resource_cost={},
                    time_estimate=10,
                    priority=BudgetPriority.HIGH
                ),
                BudgetActionOption(
                    action_id="calculate_totals",
                    description="Calculate expense totals",
                    expected_outcome="Totals calculated",
                    success_probability=0.9,
                    resource_cost={},
                    time_estimate=5,
                    priority=BudgetPriority.HIGH
                ),
                BudgetActionOption(
                    action_id="analyze_expense_patterns",
                    description="Analyze spending patterns",
                    expected_outcome="Patterns identified",
                    success_probability=0.7,
                    resource_cost={},
                    time_estimate=8,
                    priority=BudgetPriority.MEDIUM
                )
            ]
        elif "savings" in goal.lower():
            plan = [
                BudgetActionOption(
                    action_id="calculate_savings",
                    description="Calculate savings amount",
                    expected_outcome="Savings calculated",
                    success_probability=0.9,
                    resource_cost={},
                    time_estimate=5,
                    priority=BudgetPriority.HIGH
                ),
                BudgetActionOption(
                    action_id="analyze_savings_rate",
                    description="Analyze savings rate",
                    expected_outcome="Rate analyzed",
                    success_probability=0.8,
                    resource_cost={},
                    time_estimate=5,
                    priority=BudgetPriority.MEDIUM
                ),
                BudgetActionOption(
                    action_id="suggest_savings_improvements",
                    description="Suggest improvements",
                    expected_outcome="Suggestions provided",
                    success_probability=0.7,
                    resource_cost={},
                    time_estimate=10,
                    priority=BudgetPriority.MEDIUM
                )
            ]
        elif "analysis" in goal.lower():
            plan = [
                BudgetActionOption(
                    action_id="compare_percentages",
                    description="Compare budget percentages",
                    expected_outcome="Comparison done",
                    success_probability=0.8,
                    resource_cost={},
                    time_estimate=8,
                    priority=BudgetPriority.HIGH
                ),
                BudgetActionOption(
                    action_id="suggest_adjustments",
                    description="Suggest budget adjustments",
                    expected_outcome="Adjustments suggested",
                    success_probability=0.7,
                    resource_cost={},
                    time_estimate=12,
                    priority=BudgetPriority.MEDIUM
                ),
                BudgetActionOption(
                    action_id="generate_report",
                    description="Generate budget report",
                    expected_outcome="Report generated",
                    success_probability=0.9,
                    resource_cost={},
                    time_estimate=15,
                    priority=BudgetPriority.MEDIUM
                )
            ]
        
        return plan
    
    def adapt_budget_strategy(self, feedback: Dict[str, Any]):
        """
        Adapt budget decision-making strategy based on feedback
        
        Args:
            feedback: Feedback about previous budget decisions
        """
        if 'success_rate' in feedback:
            # Adjust confidence thresholds based on success rate
            if feedback['success_rate'] < 0.6:
                self.decision_rules['confidence_threshold'] = 0.8
            else:
                self.decision_rules['confidence_threshold'] = 0.6
        
        if 'preferred_actions' in feedback:
            # Boost priority for preferred action types
            for action_type in feedback['preferred_actions']:
                if action_type in self.decision_rules:
                    self.decision_rules[action_type]['priority_boost'] = 1.2
    
    def get_budget_decision_summary(self) -> Dict[str, Any]:
        """Get summary of budget decision-making performance"""
        if not self.decision_history:
            return {"total_decisions": 0}
        
        recent_decisions = self.decision_history[-10:]
        
        return {
            "total_decisions": len(self.decision_history),
            "recent_decisions": len(recent_decisions),
            "average_confidence": sum(d.confidence for d in recent_decisions) / len(recent_decisions),
            "decision_types": self._get_decision_type_distribution(),
            "current_goals": self.current_goals.copy(),
            "budget_action_distribution": self._get_budget_action_distribution()
        }
    
    def _initialize_budget_rules(self):
        """Initialize budget-specific decision-making rules"""
        self.decision_rules = {
            'confidence_threshold': 0.7,
            'max_alternatives': 5,
            'time_preference': 'efficient',  # 'efficient', 'thorough', 'balanced'
            'risk_preference': 'moderate',   # 'conservative', 'moderate', 'aggressive'
            'budget_action_types': {
                'income_processing': {'priority_boost': 1.0},
                'expense_analysis': {'priority_boost': 1.1},
                'savings_calculation': {'priority_boost': 1.2},
                'budget_comparison': {'priority_boost': 1.0},
                'recommendation_generation': {'priority_boost': 0.9}
            }
        }
    
    def _generate_budget_action_options(self, perception_result, memory_context: List[Any], 
                                       context: BudgetDecisionContext) -> List[BudgetActionOption]:
        """Generate possible budget action options based on input"""
        options = []
        
        intent = perception_result.intent
        entities = perception_result.entities
        
        # Generate actions based on budget intent
        if intent == 'analyze_income':
            options.append(BudgetActionOption(
                action_id="input_income",
                description="Process income sources",
                expected_outcome="Income processed",
                success_probability=0.9,
                resource_cost={},
                time_estimate=5,
                priority=BudgetPriority.HIGH
            ))
        elif intent == 'analyze_expenses':
            options.append(BudgetActionOption(
                action_id="categorize_expenses",
                description="Categorize expenses",
                expected_outcome="Expenses categorized",
                success_probability=0.8,
                resource_cost={},
                time_estimate=10,
                priority=BudgetPriority.HIGH
            ))
        elif intent == 'provide_summary':
            options.append(BudgetActionOption(
                action_id="compare_percentages",
                description="Compare budget percentages",
                expected_outcome="Comparison completed",
                success_probability=0.8,
                resource_cost={},
                time_estimate=8,
                priority=BudgetPriority.HIGH
            ))
        elif intent == 'calculate_savings':
            options.append(BudgetActionOption(
                action_id="calculate_savings",
                description="Calculate savings",
                expected_outcome="Savings calculated",
                success_probability=0.9,
                resource_cost={},
                time_estimate=5,
                priority=BudgetPriority.HIGH
            ))
        elif intent == 'compare_budget':
            options.append(BudgetActionOption(
                action_id="compare_percentages",
                description="Compare with guidelines",
                expected_outcome="Comparison done",
                success_probability=0.8,
                resource_cost={},
                time_estimate=8,
                priority=BudgetPriority.MEDIUM
            ))
        elif intent == 'suggest_adjustments':
            options.append(BudgetActionOption(
                action_id="suggest_adjustments",
                description="Generate recommendations",
                expected_outcome="Recommendations provided",
                success_probability=0.7,
                resource_cost={},
                time_estimate=12,
                priority=BudgetPriority.MEDIUM
            ))
        
        # Add budget learning actions
        options.append(BudgetActionOption(
            action_id="learn_from_budget_interaction",
            description="Learn from budget interaction",
            expected_outcome="Knowledge updated",
            success_probability=0.9,
            resource_cost={},
            time_estimate=2,
            priority=BudgetPriority.LOW
        ))
        
        return options
    
    def _evaluate_budget_actions(self, actions: List[BudgetActionOption], context: BudgetDecisionContext) -> List[BudgetActionOption]:
        """Evaluate and rank budget action options"""
        scored_actions = []
        
        for action in actions:
            score = self._calculate_budget_action_score(action, context)
            scored_actions.append((score, action))
        
        # Sort by score (descending)
        scored_actions.sort(key=lambda x: x[0], reverse=True)
        
        return [action for score, action in scored_actions]
    
    def _calculate_budget_action_score(self, action: BudgetActionOption, context: BudgetDecisionContext) -> float:
        """Calculate score for a budget action option"""
        base_score = action.success_probability * 0.4
        
        # Adjust for priority
        priority_multiplier = action.priority.value / 4.0
        base_score += priority_multiplier * 0.3
        
        # Adjust for budget constraints
        budget_score = self._evaluate_budget_constraints(action, context)
        base_score += budget_score * 0.2
        
        # Adjust for time constraints
        time_score = self._evaluate_time_constraints(action, context)
        base_score += time_score * 0.1
        
        return min(base_score, 1.0)
    
    def _evaluate_budget_constraints(self, action: BudgetActionOption, context: BudgetDecisionContext) -> float:
        """Evaluate how well action fits budget constraints"""
        budget_data = context.budget_data
        
        # Check if action requires specific budget data
        if action.action_id in ['calculate_savings', 'compare_percentages']:
            if not budget_data.get('income') or not budget_data.get('expenses'):
                return 0.5  # Partial score if data missing
        
        return 1.0
    
    def _evaluate_time_constraints(self, action: BudgetActionOption, context: BudgetDecisionContext) -> float:
        """Evaluate how well action fits time constraints"""
        # Simple time evaluation
        if action.time_estimate <= 5:
            return 1.0
        elif action.time_estimate <= 10:
            return 0.8
        elif action.time_estimate <= 15:
            return 0.6
        else:
            return 0.4
    
    def _create_fallback_action(self, perception_result) -> BudgetActionOption:
        """Create a fallback action when no good options are found"""
        return BudgetActionOption(
            action_id="generic_budget_response",
            description="Provide generic budget response",
            expected_outcome="Basic response given",
            success_probability=0.6,
            resource_cost={},
            time_estimate=5,
            priority=BudgetPriority.LOW
        )
    
    def _determine_budget_decision_type(self, action: BudgetActionOption, context: BudgetDecisionContext) -> BudgetDecisionType:
        """Determine the type of budget decision"""
        if action.time_estimate <= 5:
            return BudgetDecisionType.IMMEDIATE
        elif action.prerequisites:
            return BudgetDecisionType.PLANNED
        elif context.current_goal and "strategic" in context.current_goal.lower():
            return BudgetDecisionType.STRATEGIC
        else:
            return BudgetDecisionType.ADAPTIVE
    
    def _generate_budget_reasoning(self, selected_action: BudgetActionOption, 
                                 alternatives: List[BudgetActionOption], context: BudgetDecisionContext) -> str:
        """Generate reasoning for the budget decision"""
        reasoning_parts = [
            f"Selected budget action: {selected_action.description}",
            f"Success probability: {selected_action.success_probability:.2f}",
            f"Priority: {selected_action.priority.name}",
            f"Time estimate: {selected_action.time_estimate} minutes"
        ]
        
        if alternatives:
            reasoning_parts.append(f"Considered {len(alternatives)} alternatives")
        
        # Add budget-specific reasoning
        if selected_action.budget_impact:
            reasoning_parts.append(f"Budget impact: {selected_action.budget_impact}")
        
        return ". ".join(reasoning_parts) + "."
    
    def _calculate_budget_confidence(self, action: BudgetActionOption, context: BudgetDecisionContext) -> float:
        """Calculate confidence in the budget decision"""
        base_confidence = action.success_probability
        
        # Adjust based on risk tolerance
        risk_adjustment = context.risk_tolerance * 0.1
        base_confidence += risk_adjustment
        
        # Adjust based on budget data availability
        if context.budget_data:
            base_confidence += 0.1
        
        return min(base_confidence, 1.0)
    
    def _calculate_financial_implications(self, action: BudgetActionOption, context: BudgetDecisionContext) -> Dict[str, Any]:
        """Calculate financial implications of the action"""
        implications = {
            "action_type": action.action_id,
            "expected_impact": "neutral"
        }
        
        if action.action_id in ['calculate_savings', 'suggest_adjustments']:
            implications["expected_impact"] = "positive"
        elif action.action_id in ['categorize_expenses']:
            implications["expected_impact"] = "informational"
        
        return implications
    
    def _update_learning_data(self, decision: BudgetDecision):
        """Update learning data based on budget decision"""
        decision_type = decision.decision_type.value
        
        if decision_type not in self.learning_data:
            self.learning_data[decision_type] = []
        
        self.learning_data[decision_type].append(decision.confidence)
        
        # Keep only recent data
        if len(self.learning_data[decision_type]) > 100:
            self.learning_data[decision_type] = self.learning_data[decision_type][-100:]
    
    def _generate_decision_id(self) -> str:
        """Generate unique decision ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = random.randint(1000, 9999)
        return f"budget_dec_{timestamp}_{random_suffix}"
    
    def _get_decision_type_distribution(self) -> Dict[str, int]:
        """Get distribution of decision types"""
        distribution = {}
        for decision in self.decision_history:
            decision_type = decision.decision_type.value
            distribution[decision_type] = distribution.get(decision_type, 0) + 1
        return distribution
    
    def _get_budget_action_distribution(self) -> Dict[str, int]:
        """Get distribution of budget actions"""
        distribution = {}
        for decision in self.decision_history:
            action_id = decision.selected_action.action_id
            distribution[action_id] = distribution.get(action_id, 0) + 1
        return distribution


# Example usage and testing
if __name__ == "__main__":
    decision_layer = BudgetDecisionLayer()
    
    # Mock perception result
    from budget_perception import BudgetPerceptionResult
    perception_result = BudgetPerceptionResult(
        raw_input="Analyze my monthly budget",
        processed_text="analyze my monthly budget",
        intent="budget_analysis",
        entities={"timeframe": "monthly", "categories": ["budget"]},
        confidence=0.9,
        timestamp=datetime.now(),
        context={},
        budget_context={}
    )
    
    # Mock memory context
    memory_context = [
        {"content": "User prefers detailed budget analysis", "type": "preference"},
        {"content": "Previous budget showed 40% savings rate", "type": "analysis"}
    ]
    
    # Mock decision context
    context = BudgetDecisionContext(
        current_goal="Analyze monthly budget",
        available_resources={"time": 30, "tools": ["budget_tools"]},
        constraints=["Must be accurate", "Should include recommendations"],
        preferences={"detail_level": "comprehensive", "format": "structured"},
        risk_tolerance=0.7,
        budget_data={"income": 50000, "expenses": 30000}
    )
    
    print("=== Budget Decision Layer Testing ===")
    
    # Make a decision
    decision = decision_layer.make_decision(perception_result, memory_context, context)
    
    print(f"\nBudget Decision Made:")
    print(f"Action: {decision.selected_action.description}")
    print(f"Type: {decision.decision_type.value}")
    print(f"Confidence: {decision.confidence:.2f}")
    print(f"Reasoning: {decision.reasoning}")
    print(f"Financial Implications: {decision.financial_implications}")
    
    # Test multi-step planning
    plan = decision_layer.plan_budget_analysis("Analyze savings potential", context)
    print(f"\nMulti-step Plan for Savings Analysis:")
    for i, action in enumerate(plan, 1):
        print(f"{i}. {action.description} (Priority: {action.priority.name})")
    
    # Get decision summary
    summary = decision_layer.get_budget_decision_summary()
    print(f"\nBudget Decision Summary:")
    print(f"Total decisions: {summary['total_decisions']}")
    print(f"Average confidence: {summary['average_confidence']:.2f}")
    print(f"Decision types: {summary['decision_types']}")
    print(f"Budget actions: {summary['budget_action_distribution']}")
