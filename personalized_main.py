"""
Budget Tracker Cognitive Architecture - Enhanced with User Preferences
This file integrates all 4 cognitive layers with personalized user preferences
for intelligent budget tracking and analysis using Google Gemini Flash 2.0.
"""

import asyncio
from datetime import datetime
from typing import Dict, Optional, Any
from dotenv import load_dotenv

# Import the 4 cognitive layers
from budget_perception import BudgetPerceptionLayer, BudgetPerceptionResult
from budget_memory import BudgetMemoryLayer, BudgetMemoryQuery
from budget_decision import BudgetDecisionLayer, BudgetDecisionContext
from budget_action import BudgetActionLayer, BudgetActionType, BudgetActionStatus

# Import preference system
from budget_preferences import (
    BudgetPreferenceCollector,
    BudgetPreferences,
    create_preference_prompt,
)

# Import MCP components for tool integration (optional)
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    MCP_AVAILABLE = True
except ImportError:
    print("Warning: MCP not available, running without MCP integration")
    MCP_AVAILABLE = False


class PersonalizedBudgetCognitiveArchitecture:
    """
    Enhanced budget cognitive architecture with user preference integration
    """

    def __init__(self):
        try:
            # Initialize preference collector
            self.preference_collector = BudgetPreferenceCollector()
            self.user_preferences = None
            self.personalized_prompt = None

            # Initialize all 4 cognitive layers
            self.perception = BudgetPerceptionLayer()
            self.memory = BudgetMemoryLayer()
            self.decision = BudgetDecisionLayer()
            self.action = BudgetActionLayer()

            # Initialize MCP session for tool integration
            self.mcp_session = None

            print(
                "Personalized Budget Cognitive Architecture initialized successfully with Gemini Flash 2.0"
            )
        except Exception as e:
            print(f"Error initializing budget cognitive architecture: {e}")
            raise

    def _get_enum_value(self, enum_obj):
        """Safely get enum value, handling both enum and string cases"""
        if hasattr(enum_obj, 'value'):
            return enum_obj.value
        return str(enum_obj)

    async def setup_user_preferences(self, skip_collection: bool = False) -> bool:
        """Setup user preferences before starting the agentic flow"""
        print("=== Setting Up Your Personalized Budget Experience ===")

        # Try to load existing preferences first
        if not skip_collection and self.preference_collector.load_preferences():
            self.user_preferences = self.preference_collector.preferences
            print("+ Loaded existing preferences")
        else:
            if skip_collection:
                print("Using default preferences")
                self.user_preferences = self.preference_collector.preferences
            else:
                print("Let's collect your budget preferences...")
                self.user_preferences = self.preference_collector.collect_preferences()
                self.preference_collector.save_preferences()

        # Generate personalized prompt
        self.personalized_prompt = create_preference_prompt(self.user_preferences)

        # Store preferences in memory
        self.memory.store(
            f"User preferences: {self._get_enum_value(self.user_preferences.currency)} currency, "
            f"{self._get_enum_value(self.user_preferences.detail_level)} detail level, "
            f"{self.user_preferences.savings_goal_percentage}% savings goal",
            "preference",
            0.9,
            ["user_preferences", "personalization"],
        )

        print("+ User preferences configured successfully")
        return True

    async def initialize_mcp_session(self):
        """Initialize MCP session for budget tools"""
        if not MCP_AVAILABLE:
            print("MCP not available, skipping MCP initialization")
            return False

        try:
            server_params = StdioServerParameters(
                command="python", args=["budget_tracker_tools.py"], cwd="."
            )

            # Use proper async context manager
            self.stdio_client = stdio_client(server_params)
            self.read, self.write = await self.stdio_client.__aenter__()
            self.mcp_session = ClientSession(self.read, self.write)
            await self.mcp_session.initialize()

            print("MCP session initialized successfully")
            return True
        except Exception as e:
            print(f"Error initializing MCP session: {e}")
            print("Continuing without MCP integration...")
            return False

    async def process_budget_request(
        self, user_input: str, budget_context: Optional[Dict] = None
    ) -> dict:
        """
        Process a budget request through all 4 cognitive layers with personalization

        Args:
            user_input: User's budget-related input
            budget_context: Optional context from previous interactions

        Returns:
            Dictionary with processing results and personalized summary
        """
        print(f"\n=== Processing Personalized Budget Request: '{user_input}' ===")

        try:
            # 1. PERCEPTION LAYER - Understand the input with personalization
            print("\n1. PERCEPTION LAYER (Gemini Flash 2.0 + Personalization):")

            # Enhance perception with user preferences
            enhanced_input = self._enhance_input_with_preferences(user_input)
            perception_result = self.perception.process_input(
                enhanced_input, budget_context
            )

            print(f"   Intent: {perception_result.intent}")
            print(f"   Entities: {perception_result.entities}")
            print(f"   Confidence: {perception_result.confidence:.2f}")
            print(f"   Currency Context: {self._get_enum_value(self.user_preferences.currency)}")

            # 2. MEMORY LAYER - Retrieve relevant memories including preferences
            print("\n2. MEMORY LAYER:")
            memory_query = BudgetMemoryQuery(
                query_text=user_input,
                memory_types=["income", "expense", "analysis", "preference"],
                min_importance=0.3,
                max_results=5,
            )
            relevant_memories = self.memory.retrieve(memory_query)
            print(f"   Retrieved {len(relevant_memories)} relevant memories")
            for memory in relevant_memories[:3]:  # Show first 3
                print(f"   - {memory.content[:50]}... (Type: {memory.memory_type})")

            # Update working memory
            self.memory.update_working_memory(relevant_memories)

            # 3. DECISION LAYER - Make personalized decisions
            print("\n3. DECISION LAYER:")
            decision_context = BudgetDecisionContext(
                current_goal=f"Process budget request: {perception_result.intent} with user preferences",
                available_resources=self._extract_available_data(
                    perception_result, relevant_memories
                ),
                constraints=self._get_personalized_constraints(),
                preferences=self._get_personalized_preferences(),
                risk_tolerance=self._get_risk_tolerance_value(),
                budget_data=self._extract_available_data(
                    perception_result, relevant_memories
                ),
            )

            decision_result = self.decision.make_decision(
                perception_result, relevant_memories, decision_context
            )
            print(f"   Decision Type: {decision_result.decision_type.value}")
            print(f"   Selected Action: {decision_result.selected_action.description}")
            print(f"   Confidence: {decision_result.confidence:.2f}")
            print(f"   Reasoning: {decision_result.reasoning}")

            # 4. ACTION LAYER - Execute with personalization
            print("\n4. ACTION LAYER:")
            action_id = (
                f"personalized_budget_action_{datetime.now().strftime('%H%M%S')}"
            )

            # Map decision to action type
            action_type = self._map_decision_to_action_type(
                decision_result.decision_type
            )
            action_params = self._prepare_personalized_action_parameters(
                perception_result, decision_result
            )

            action_result = self.action.execute_action_sync(
                action_id, action_type, action_params
            )
            print(f"   Action Status: {action_result.status.value}")
            print(f"   Execution Time: {action_result.execution_time:.2f}s")
            if action_result.output:
                print(f"   Output: {str(action_result.output)[:100]}...")

            # Store results in memory
            if action_result.financial_data:
                self.memory.store_analysis_result(
                    f"personalized_budget_processing_{perception_result.intent}",
                    action_result.financial_data,
                )

            # 5. LEARNING - Update memory with personalized information
            print("\n5. LEARNING:")
            learning_summary = f"User asked: {user_input}, Action: {decision_result.selected_action.description}, Result: {action_result.status.value}, Preferences: {self._get_enum_value(self.user_preferences.detail_level)}"
            self.memory.store(
                learning_summary,
                "context",
                0.6,
                ["learning", "interaction", "personalized"],
            )
            print(f"   Learned: {learning_summary[:80]}...")

            # Generate personalized summary
            summary = self._generate_personalized_summary(
                perception_result, decision_result, action_result
            )

            return {
                "perception": perception_result,
                "memories": relevant_memories,
                "decision": decision_result,
                "action": action_result,
                "summary": summary,
                "personalized_prompt": self.personalized_prompt,
                "user_preferences": self.user_preferences,
                "timestamp": datetime.now(),
            }

        except Exception as e:
            print(f"Error processing budget request: {e}")
            return {
                "error": str(e),
                "summary": f"Error processing request: {e}",
                "timestamp": datetime.now(),
            }

    def _enhance_input_with_preferences(self, user_input: str) -> str:
        """Enhance user input with preference context"""
        enhanced = f"""
User Input: {user_input}

User Context:
- Currency: {self._get_enum_value(self.user_preferences.currency)}
- Income Range: {self.user_preferences.monthly_income_range.replace("_", " ").title()}
- Priority Categories: {", ".join(self.user_preferences.priority_categories)}
- Savings Goal: {self.user_preferences.savings_goal_percentage}%
- Risk Tolerance: {self._get_enum_value(self.user_preferences.risk_tolerance)}

Please analyze this budget request considering the user's preferences and financial context.
"""
        return enhanced

    def _get_personalized_constraints(self) -> list:
        """Get personalized constraints based on user preferences"""
        constraints = ["be helpful", "be accurate", "provide actionable advice"]

        # Add preference-based constraints
        if self._get_enum_value(self.user_preferences.risk_tolerance) == "conservative":
            constraints.append("prioritize safe financial advice")
        elif self._get_enum_value(self.user_preferences.risk_tolerance) == "aggressive":
            constraints.append("consider higher-risk opportunities")

        if self.user_preferences.debt_payoff_priority:
            constraints.append("prioritize debt reduction strategies")

        return constraints

    def _get_personalized_preferences(self) -> dict:
        """Get personalized preferences dict"""
        return {
            "detail_level": self._get_enum_value(self.user_preferences.detail_level),
            "currency": self._get_enum_value(self.user_preferences.currency),
            "preferred_format": self.user_preferences.preferred_format,
            "priority_categories": self.user_preferences.priority_categories,
            "flexible_categories": self.user_preferences.flexible_categories,
            "savings_goal": self.user_preferences.savings_goal_percentage,
            "emergency_fund_months": self.user_preferences.emergency_fund_months,
        }

    def _get_risk_tolerance_value(self) -> float:
        """Convert risk tolerance to numeric value"""
        risk_mapping = {"conservative": 0.3, "moderate": 0.5, "aggressive": 0.8}
        return risk_mapping.get(self._get_enum_value(self.user_preferences.risk_tolerance), 0.5)

    def _extract_available_data(
        self, perception_result: BudgetPerceptionResult, memories: list
    ) -> Dict[str, Any]:
        """Extract available data from perception and memories"""
        available_data = {}

        # Extract from perception entities
        if perception_result.entities:
            available_data.update(perception_result.entities)

        # Extract from memories
        for memory in memories:
            if memory.financial_data:
                available_data.update(memory.financial_data)

        # Add user preferences as context
        available_data["user_preferences"] = {
            "currency": self._get_enum_value(self.user_preferences.currency),
            "savings_goal": self.user_preferences.savings_goal_percentage,
            "priority_categories": self.user_preferences.priority_categories,
            "risk_tolerance": self._get_enum_value(self.user_preferences.risk_tolerance),
        }

        return available_data

    def _map_decision_to_action_type(self, decision_type) -> BudgetActionType:
        """Map decision type to action type"""
        mapping = {
            "analyze_income": BudgetActionType.INCOME_PROCESSING,
            "analyze_expenses": BudgetActionType.EXPENSE_CATEGORIZATION,
            "calculate_savings": BudgetActionType.CALCULATION,
            "compare_budget": BudgetActionType.ANALYSIS,
            "suggest_adjustments": BudgetActionType.RECOMMENDATION,
            "provide_summary": BudgetActionType.REPORT_GENERATION,
            "request_clarification": BudgetActionType.REPORT_GENERATION,
            "greeting_response": BudgetActionType.REPORT_GENERATION,
            "unknown": BudgetActionType.REPORT_GENERATION,
        }
        return mapping.get(decision_type.value, BudgetActionType.REPORT_GENERATION)

    def _prepare_personalized_action_parameters(
        self, perception_result: BudgetPerceptionResult, decision_result
    ) -> Dict[str, Any]:
        """Prepare personalized parameters for action execution"""
        params = {}

        # Add entities from perception
        if perception_result.entities:
            params.update(perception_result.entities)

        # Add decision-specific parameters
        if decision_result.decision_type.value == "calculate_savings":
            params["calculation_type"] = "savings"
            params["target_savings_rate"] = (
                self.user_preferences.savings_goal_percentage
            )
        elif decision_result.decision_type.value == "compare_budget":
            params["analysis_type"] = "percentage_comparison"
            params["priority_categories"] = self.user_preferences.priority_categories

        # Add user preferences to parameters
        params["user_currency"] = self._get_enum_value(self.user_preferences.currency)
        params["user_risk_tolerance"] = self._get_enum_value(self.user_preferences.risk_tolerance)
        params["user_detail_level"] = self._get_enum_value(self.user_preferences.detail_level)

        return params

    def _generate_personalized_summary(
        self, perception_result: BudgetPerceptionResult, decision_result, action_result
    ) -> str:
        """Generate a personalized summary based on user preferences"""
        if (
            action_result.status == BudgetActionStatus.COMPLETED
            and action_result.output
        ):
            if isinstance(action_result.output, dict):
                if "message" in action_result.output:
                    return f"[{self._get_enum_value(self.user_preferences.currency)}] {action_result.output['message']}"
                elif "savings_amount" in action_result.output:
                    return f"[{self._get_enum_value(self.user_preferences.currency)}] Budget analysis complete. {action_result.output.get('message', 'Savings calculated successfully.')}"
                else:
                    return f"[{self._get_enum_value(self.user_preferences.currency)}] Budget processing complete for intent: {perception_result.intent}"
            else:
                return f"[{self._get_enum_value(self.user_preferences.currency)}] Budget processing completed: {str(action_result.output)[:100]}"
        else:
            return f"[{self._get_enum_value(self.user_preferences.currency)}] Budget request processed with intent: {perception_result.intent}"

    def get_budget_system_status(self) -> Dict[str, Any]:
        """Get current status of all cognitive layers"""
        return {
            "perception_status": "active",
            "memory_summary": self.memory.get_budget_summary(),
            "decision_summary": self.decision.get_budget_decision_summary(),
            "action_summary": self.action.get_budget_execution_summary(),
            "user_preferences": {
                "currency": self._get_enum_value(self.user_preferences.currency)
                if self.user_preferences
                else "not_set",
                "detail_level": self._get_enum_value(self.user_preferences.detail_level)
                if self.user_preferences
                else "not_set",
                "savings_goal": self.user_preferences.savings_goal_percentage
                if self.user_preferences
                else 0,
            },
        }

    async def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, "stdio_client") and self.stdio_client:
            try:
                await self.stdio_client.__aexit__(None, None, None)
            except Exception as e:
                print(f"Error during cleanup: {e}")


async def main():
    """Main function to demonstrate the personalized budget cognitive architecture"""
    print(
        "=== Personalized Budget Cognitive Architecture Demo with Gemini Flash 2.0 ==="
    )

    budget_system = None

    try:
        # Create the budget cognitive system
        budget_system = PersonalizedBudgetCognitiveArchitecture()

        # Setup user preferences
        await budget_system.setup_user_preferences(skip_collection=False)

        # Initialize MCP session with timeout
        print("\nInitializing MCP session...")
        try:
            mcp_initialized = await asyncio.wait_for(
                budget_system.initialize_mcp_session(), timeout=10.0
            )
            if not mcp_initialized:
                print(
                    "Warning: MCP session not initialized, some features may not work"
                )
        except asyncio.TimeoutError:
            print(
                "Warning: MCP session initialization timed out, continuing without MCP..."
            )
        except Exception as e:
            print(f"Warning: MCP initialization failed: {e}")

        # Test different types of budget requests
        test_requests = [
            "I earn 50000 rupees per month from salary and 5000 from freelance work",
            "My monthly expenses are rent: 15000, groceries: 8000, transport: 3000, entertainment: 2000",
            "Can you analyze my budget and tell me how much I'm saving?",
            "Compare my spending percentages with recommended guidelines",
            "Suggest ways to improve my budget",
        ]

        print(f"\nProcessing {len(test_requests)} personalized test requests...")

        for i, request in enumerate(test_requests, 1):
            print(f"\n--- Test Request {i}/{len(test_requests)} ---")
            try:
                result = await asyncio.wait_for(
                    budget_system.process_budget_request(request), timeout=30.0
                )
                print(f"\nPERSONALIZED SUMMARY: {result['summary']}")
                print("=" * 80)
            except asyncio.TimeoutError:
                print(f"Request {i} timed out, skipping...")
            except Exception as e:
                print(f"Error processing request {i}: {e}")

        # Show final system status
        print("\n=== Final Personalized Budget System Status ===")
        status = budget_system.get_budget_system_status()
        print(
            f"Memory items: {status['memory_summary']['short_term_count'] + status['memory_summary']['long_term_count']}"
        )
        print(f"Total decisions: {status['decision_summary']['total_decisions']}")
        print(f"Total actions: {status['action_summary']['total_executions']}")
        print(f"Success rate: {status['action_summary']['success_rate']:.2f}")
        print(f"User Currency: {status['user_preferences']['currency']}")
        print(f"User Detail Level: {status['user_preferences']['detail_level']}")
        print(f"User Savings Goal: {status['user_preferences']['savings_goal']}%")

    except ValueError as e:
        print(f"Error: {e}")
        print("Please set the GEMINI_API_KEY environment variable")
    except Exception as e:
        print(f"Unexpected error: {e}")
        print("The system will fall back to rule-based processing")
    finally:
        # Cleanup
        if budget_system:
            try:
                await budget_system.cleanup()
            except Exception as e:
                print(f"Error during cleanup: {e}")

        print("\nDemo completed!")


if __name__ == "__main__":
    # Load environment variables
    load_dotenv()

    # Run the demo
    asyncio.run(main())
