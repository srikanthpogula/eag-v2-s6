"""
Budget Tracker Cognitive Architecture - Simple Test Version
This version tests the cognitive layers without MCP integration to avoid hanging issues.
"""

import os
import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Import the 4 cognitive layers
from budget_perception import BudgetPerceptionLayer, BudgetPerceptionResult
from budget_memory import BudgetMemoryLayer, BudgetMemoryQuery
from budget_decision import BudgetDecisionLayer, BudgetDecisionContext
from budget_action import BudgetActionLayer, BudgetActionType, BudgetActionStatus


class SimpleBudgetCognitiveArchitecture:
    """
    Simplified budget cognitive architecture for testing without MCP
    """

    def __init__(self):
        try:
            # Initialize all 4 cognitive layers
            self.perception = BudgetPerceptionLayer()
            self.memory = BudgetMemoryLayer()
            self.decision = BudgetDecisionLayer()
            self.action = BudgetActionLayer()

            print(
                "Simple Budget Cognitive Architecture initialized successfully with Gemini Flash 2.0"
            )
        except Exception as e:
            print(f"Error initializing budget cognitive architecture: {e}")
            raise

    async def process_budget_request(
        self, user_input: str, budget_context: Optional[Dict] = None
    ) -> dict:
        """
        Process a budget request through all 4 cognitive layers

        Args:
            user_input: User's budget-related input
            budget_context: Optional context from previous interactions

        Returns:
            Dictionary with processing results and summary
        """
        print(f"\n=== Processing Budget Request: '{user_input}' ===")

        try:
            # 1. PERCEPTION LAYER - Understand the input
            print("\n1. PERCEPTION LAYER (Gemini Flash 2.0):")
            perception_result = self.perception.process_input(
                user_input, budget_context
            )
            print(f"   Intent: {perception_result.intent}")
            print(f"   Entities: {perception_result.entities}")
            print(f"   Confidence: {perception_result.confidence:.2f}")

            # 2. MEMORY LAYER - Retrieve relevant memories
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

            # 3. DECISION LAYER - Make intelligent decisions
            print("\n3. DECISION LAYER:")
            decision_context = BudgetDecisionContext(
                current_goal=f"Process budget request: {perception_result.intent}",
                available_resources=self._extract_available_data(
                    perception_result, relevant_memories
                ),
                constraints=["be helpful", "be accurate", "provide actionable advice"],
                preferences={"detail_level": "medium", "currency": "INR"},
                risk_tolerance=0.5,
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

            # 4. ACTION LAYER - Execute the decision
            print("\n4. ACTION LAYER:")
            action_id = f"budget_action_{datetime.now().strftime('%H%M%S')}"

            # Map decision to action type
            action_type = self._map_decision_to_action_type(
                decision_result.decision_type
            )
            action_params = self._prepare_action_parameters(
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
                    f"budget_processing_{perception_result.intent}",
                    action_result.financial_data,
                )

            # 5. LEARNING - Update memory with new information
            print("\n5. LEARNING:")
            learning_summary = f"User asked: {user_input}, Action: {decision_result.selected_action.description}, Result: {action_result.status.value}"
            self.memory.store(
                learning_summary, "context", 0.6, ["learning", "interaction"]
            )
            print(f"   Learned: {learning_summary[:80]}...")

            # Generate summary
            summary = self._generate_summary(
                perception_result, decision_result, action_result
            )

            return {
                "perception": perception_result,
                "memories": relevant_memories,
                "decision": decision_result,
                "action": action_result,
                "summary": summary,
                "timestamp": datetime.now(),
            }

        except Exception as e:
            print(f"Error processing budget request: {e}")
            return {
                "error": str(e),
                "summary": f"Error processing request: {e}",
                "timestamp": datetime.now(),
            }

    def _extract_available_data(
        self, perception_result: BudgetPerceptionResult, memories: List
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

    def _prepare_action_parameters(
        self, perception_result: BudgetPerceptionResult, decision_result
    ) -> Dict[str, Any]:
        """Prepare parameters for action execution"""
        params = {}

        # Add entities from perception
        if perception_result.entities:
            params.update(perception_result.entities)

        # Add decision-specific parameters
        if decision_result.decision_type.value == "calculate_savings":
            params["calculation_type"] = "savings"
        elif decision_result.decision_type.value == "compare_budget":
            params["analysis_type"] = "percentage_comparison"

        return params

    def _generate_summary(
        self, perception_result: BudgetPerceptionResult, decision_result, action_result
    ) -> str:
        """Generate a human-readable summary"""
        if (
            action_result.status == BudgetActionStatus.COMPLETED
            and action_result.output
        ):
            if isinstance(action_result.output, dict):
                if "message" in action_result.output:
                    return action_result.output["message"]
                elif "savings_amount" in action_result.output:
                    return f"Budget analysis complete. {action_result.output.get('message', 'Savings calculated successfully.')}"
                else:
                    return f"Budget processing complete for intent: {perception_result.intent}"
            else:
                return f"Budget processing completed: {str(action_result.output)[:100]}"
        else:
            return f"Budget request processed with intent: {perception_result.intent}"

    def get_budget_system_status(self) -> Dict[str, Any]:
        """Get current status of all cognitive layers"""
        return {
            "perception_status": "active",
            "memory_summary": self.memory.get_budget_summary(),
            "decision_summary": self.decision.get_budget_decision_summary(),
            "action_summary": self.action.get_budget_execution_summary(),
        }


async def main():
    """Main function to demonstrate the simple budget cognitive architecture"""
    print("=== Simple Budget Cognitive Architecture Demo with Gemini Flash 2.0 ===")

    budget_system = None

    try:
        # Create the budget cognitive system
        budget_system = SimpleBudgetCognitiveArchitecture()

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
                print(f"\nSUMMARY: {result['summary']}")
                print("=" * 80)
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

    print("\nDemo completed!")


if __name__ == "__main__":
    # Load environment variables
    load_dotenv()

    # Run the demo
    asyncio.run(main())
