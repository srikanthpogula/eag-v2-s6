"""
Budget Tracker Cognitive Architecture - Main Integration
This file integrates all 4 cognitive layers (Perception, Memory, Decision-Making, Action)
for intelligent budget tracking and analysis using Google Gemini Flash 2.0.
"""

import asyncio
from datetime import datetime
from typing import Dict, Optional
from dotenv import load_dotenv

# Import the 4 cognitive layers
from budget_perception import BudgetPerceptionLayer, BudgetPerceptionResult
from budget_memory import BudgetMemoryLayer, BudgetMemoryQuery
from budget_decision import BudgetDecisionLayer, BudgetDecisionContext
from budget_action import BudgetActionLayer, BudgetActionType, BudgetActionStatus

# Import MCP components for tool integration (optional)
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    MCP_AVAILABLE = True
except ImportError:
    print("Warning: MCP not available, running without MCP integration")
    MCP_AVAILABLE = False


class BudgetCognitiveArchitecture:
    """
    Complete budget cognitive architecture integrating all four layers
    """

    def __init__(self):
        try:
            # Initialize all 4 cognitive layers
            self.perception = BudgetPerceptionLayer()
            self.memory = BudgetMemoryLayer()
            self.decision = BudgetDecisionLayer()
            self.action = BudgetActionLayer()

            # Initialize MCP session for tool integration
            self.mcp_session = None

            print(
                "Budget Cognitive Architecture initialized successfully with Gemini Flash 2.0"
            )
        except Exception as e:
            print(f"Error initializing budget cognitive architecture: {e}")
            raise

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
        Process a budget request through all four cognitive layers

        Args:
            user_input: Raw input from the user
            budget_context: Optional budget context (income, expenses, etc.)

        Returns:
            Dictionary with processing results from all layers
        """
        print(f"\n=== Processing Budget Request: '{user_input}' ===")

        # 1. PERCEPTION LAYER - Understand the budget input
        print("\n1. PERCEPTION LAYER (Gemini Flash 2.0):")
        try:
            perception_result = self.perception.process_input(
                user_input, budget_context=budget_context
            )
            print(f"   Intent: {perception_result.intent}")
            print(f"   Entities: {perception_result.entities}")
            print(f"   Confidence: {perception_result.confidence:.2f}")
        except Exception as e:
            print(f"   Error in perception layer: {e}")
            perception_result = self._create_fallback_perception(user_input)

        # 2. MEMORY LAYER - Retrieve relevant budget knowledge
        print("\n2. MEMORY LAYER:")
        memory_query = BudgetMemoryQuery(
            query_text=user_input,
            memory_types=["income", "expense", "analysis", "preference"],
            min_importance=0.3,
            max_results=5,
        )
        relevant_memories = self.memory.retrieve(memory_query)
        print(f"   Retrieved {len(relevant_memories)} relevant budget memories")
        for memory in relevant_memories:
            print(f"   - {memory.content[:50]}... (Type: {memory.memory_type})")

        # Update working memory
        self.memory.update_working_memory(relevant_memories)

        # 3. DECISION LAYER - Make intelligent budget decisions
        print("\n3. DECISION LAYER:")
        context = BudgetDecisionContext(
            current_goal="Help user with budget analysis",
            available_resources={"time": 30, "tools": ["budget_tools", "mcp_tools"]},
            constraints=["Must be accurate", "Should provide actionable insights"],
            preferences={"detail_level": "comprehensive", "format": "structured"},
            risk_tolerance=0.7,
            budget_data=budget_context or {},
        )

        decision = self.decision.make_decision(
            perception_result, relevant_memories, context
        )
        print(f"   Decision Type: {decision.decision_type.value}")
        print(f"   Selected Action: {decision.selected_action.description}")
        print(f"   Confidence: {decision.confidence:.2f}")
        print(f"   Reasoning: {decision.reasoning}")

        # 4. ACTION LAYER - Execute the budget decision
        print("\n4. ACTION LAYER:")
        action_result = await self._execute_budget_action(decision, user_input)

        print(f"   Action Status: {action_result.status.value}")
        print(f"   Execution Time: {action_result.execution_time:.2f}s")
        if action_result.output:
            print(f"   Output: {str(action_result.output)[:100]}...")

        # 5. LEARNING - Update memory with new budget experience
        print("\n5. LEARNING:")
        self._learn_from_budget_interaction(perception_result, decision, action_result)

        return {
            "perception": perception_result,
            "memories": relevant_memories,
            "decision": decision,
            "action_result": action_result,
            "summary": self._generate_budget_summary(
                perception_result, decision, action_result
            ),
        }

    async def _execute_budget_action(self, decision, user_input: str):
        """Execute budget action with MCP tool integration"""
        action_option = decision.selected_action

        # Map decision action to action layer type
        action_type = self._map_to_budget_action_type(action_option.action_id)

        # Prepare parameters for action execution
        parameters = self._prepare_budget_action_parameters(action_option, user_input)

        # Execute the action
        action_result = self.action.execute_action_sync(
            decision.decision_id, action_type, parameters
        )

        # If it's an MCP tool call, execute it through MCP session
        if action_option.action_id in [
            "input_income",
            "categorize_expenses",
            "calculate_totals",
            "calculate_savings",
            "compare_percentages",
            "suggest_adjustments",
        ]:
            if self.mcp_session:
                try:
                    mcp_result = await self.mcp_session.call_tool(
                        action_option.action_id, arguments=parameters
                    )
                    if mcp_result and mcp_result.content:
                        # Update action result with MCP output
                        action_result.output = {
                            "mcp_result": mcp_result.content[0].text
                            if mcp_result.content
                            else "",
                            "original_output": action_result.output,
                        }
                        action_result.status = BudgetActionStatus.COMPLETED
                except Exception as e:
                    print(f"   MCP tool call failed: {e}")
                    action_result.error_message = f"MCP error: {e}"
                    action_result.status = BudgetActionStatus.FAILED

        return action_result

    def _map_to_budget_action_type(self, action_id: str) -> BudgetActionType:
        """Map decision action to budget action layer type"""
        mapping = {
            "input_income": BudgetActionType.INCOME_PROCESSING,
            "categorize_expenses": BudgetActionType.EXPENSE_CATEGORIZATION,
            "calculate_totals": BudgetActionType.CALCULATION,
            "calculate_savings": BudgetActionType.CALCULATION,
            "compare_percentages": BudgetActionType.ANALYSIS,
            "suggest_adjustments": BudgetActionType.RECOMMENDATION,
            "generate_report": BudgetActionType.REPORT_GENERATION,
            "mcp_tool_call": BudgetActionType.MCP_TOOL_CALL,
        }
        return mapping.get(action_id, BudgetActionType.CALCULATION)

    def _prepare_budget_action_parameters(self, action_option, user_input: str) -> dict:
        """Prepare parameters for budget action execution"""
        if action_option.action_id == "input_income":
            return {
                "income_sources": user_input,
                "tool_name": "input_income",
                "tool_args": {"income_sources": user_input},
            }
        elif action_option.action_id == "categorize_expenses":
            return {
                "expense_list": user_input,
                "tool_name": "categorize_expenses",
                "tool_args": {"expense_list": user_input},
            }
        elif action_option.action_id == "calculate_totals":
            return {
                "calculation_type": "totals",
                "expenses": {"category_totals": {}},
                "tool_name": "calculate_totals",
                "tool_args": {"expenses": "{}"},
            }
        elif action_option.action_id == "calculate_savings":
            return {
                "calculation_type": "savings",
                "income": 50000,  # Default values
                "expenses": 30000,
                "tool_name": "calculate_savings",
                "tool_args": {"income": 50000, "expenses": 30000},
            }
        elif action_option.action_id == "compare_percentages":
            return {
                "analysis_type": "percentage_comparison",
                "expenses": {"percentages": {}},
                "income": 50000,
                "tool_name": "compare_percentages",
                "tool_args": {"expenses": "{}", "income": 50000},
            }
        elif action_option.action_id == "suggest_adjustments":
            return {
                "analysis": {"analysis": {}},
                "tool_name": "suggest_adjustments",
                "tool_args": {"analysis": "{}"},
            }
        else:
            return {"tool_name": action_option.action_id, "tool_args": {}}

    def _create_fallback_perception(self, user_input: str):
        """Create a fallback perception result when Gemini fails"""
        return BudgetPerceptionResult(
            raw_input=user_input,
            processed_text=user_input.lower().strip(),
            intent="unknown",
            entities={},
            confidence=0.3,
            timestamp=datetime.now(),
            context={},
            budget_context={},
        )

    def _learn_from_budget_interaction(
        self, perception_result, decision, action_result
    ):
        """Learn from the budget interaction and update memory"""
        # Store the interaction as experience
        interaction_summary = f"User asked: {perception_result.raw_input}, Action: {decision.selected_action.description}"

        # Calculate learning importance based on success
        importance = 0.5
        if action_result.status == BudgetActionStatus.COMPLETED:
            importance = 0.7

        # Store financial data if available
        financial_data = (
            action_result.financial_data if action_result.financial_data else {}
        )

        self.memory.store(
            interaction_summary,
            "analysis",
            importance,
            ["interaction", perception_result.intent],
            financial_data=financial_data,
        )

        print(f"   Learned: {interaction_summary[:50]}...")

    def _generate_budget_summary(
        self, perception_result, decision, action_result
    ) -> str:
        """Generate a summary of the budget processing"""
        return (
            f"Processed '{perception_result.raw_input}' with {decision.decision_type.value} decision, "
            f"executed {decision.selected_action.description} in {action_result.execution_time:.2f}s"
        )

    def get_budget_system_status(self) -> dict:
        """Get comprehensive budget system status"""
        return {
            "perception_context": self.perception.get_context_summary(),
            "memory_summary": self.memory.get_budget_summary(),
            "decision_summary": self.decision.get_budget_decision_summary(),
            "action_summary": self.action.get_budget_execution_summary(),
        }

    async def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, "stdio_client") and self.stdio_client:
            try:
                await self.stdio_client.__aexit__(None, None, None)
            except Exception as e:
                print(f"Error during cleanup: {e}")


async def main():
    """Main function to demonstrate the budget cognitive architecture"""
    print("=== Budget Cognitive Architecture Demo with Gemini Flash 2.0 ===")

    budget_system = None

    try:
        # Create the budget cognitive system
        budget_system = BudgetCognitiveArchitecture()

        # Initialize MCP session with timeout
        print("Initializing MCP session...")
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

        print(f"\nProcessing {len(test_requests)} test requests...")

        for i, request in enumerate(test_requests, 1):
            print(f"\n--- Test Request {i}/{len(test_requests)} ---")
            try:
                result = await asyncio.wait_for(
                    budget_system.process_budget_request(request), timeout=30.0
                )
                print(f"Summary: {result['summary']}")
                print("-" * 60)
            except asyncio.TimeoutError:
                print(f"Request {i} timed out, skipping...")
            except Exception as e:
                print(f"Error processing request {i}: {e}")

        # Show final system status
        print("\n=== Final Budget System Status ===")
        status = budget_system.get_budget_system_status()
        print(
            f"Memory items: {status['memory_summary']['short_term_count'] + status['memory_summary']['long_term_count']}"
        )
        print(f"Total decisions: {status['decision_summary']['total_decisions']}")
        print(f"Total actions: {status['action_summary']['total_executions']}")
        print(f"Success rate: {status['action_summary']['success_rate']:.2f}")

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

    # Run the main function
    asyncio.run(main())
