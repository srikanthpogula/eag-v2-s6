"""
Budget Analysis Tool - Non-Interactive Demo
This script demonstrates the budget analysis tool with predefined examples
without requiring interactive input.
"""

import asyncio
from dotenv import load_dotenv
from personalized_main import PersonalizedBudgetCognitiveArchitecture


async def demo_budget_analysis():
    """Non-interactive budget analysis demo"""
    print("=== Budget Analysis Tool Demo ===")
    print("Powered by Pydantic + Gemini Flash 2.0 + 4 Cognitive Layers")
    print("=" * 60)

    # Initialize the system
    budget_system = PersonalizedBudgetCognitiveArchitecture()

    # Setup preferences (will load from budget_preferences.json)
    print("Loading your saved preferences...")
    await budget_system.setup_user_preferences(skip_collection=True)

    print(f"+ Currency: {budget_system.user_preferences.currency}")
    print(f"+ Detail Level: {budget_system.user_preferences.detail_level}")
    print(f"+ Risk Tolerance: {budget_system.user_preferences.risk_tolerance}")
    print(f"+ Savings Goal: {budget_system.user_preferences.savings_goal_percentage}%")
    print(f"+ Format: {budget_system.user_preferences.preferred_format}")
    print()

    # Initialize MCP (optional)
    print("Initializing MCP tools...")
    try:
        mcp_initialized = await asyncio.wait_for(
            budget_system.initialize_mcp_session(), timeout=10.0
        )
        if mcp_initialized:
            print("+ MCP tools ready for advanced analysis")
        else:
            print("! MCP not available, using basic analysis")
    except Exception as e:
        print(f"! MCP initialization failed: {e}")
        print("Continuing with basic analysis...")

    print("\n" + "=" * 60)
    print("RUNNING BUDGET ANALYSIS EXAMPLES")
    print("=" * 60)

    # Predefined budget analysis examples
    demo_inputs = [
        "I earn 75,000 rupees per month from salary and 15,000 from freelance work",
        "My monthly expenses are rent: 30,000, groceries: 12,000, transport: 8,000, entertainment: 5,000, utilities: 3,000",
        "Can you analyze my budget and tell me how much I'm saving?",
        "Compare my spending percentages with recommended guidelines",
        "Suggest ways to improve my budget and increase savings"
    ]

    for i, user_input in enumerate(demo_inputs, 1):
        print(f"\n--- EXAMPLE {i}/{len(demo_inputs)} ---")
        print(f"Input: '{user_input}'")
        print("-" * 50)

        try:
            # Process the request through all 4 cognitive layers
            result = await asyncio.wait_for(
                budget_system.process_budget_request(user_input), timeout=30.0
            )

            # Display results
            print(f"\nANALYSIS RESULT:")
            print(f"Summary: {result['summary']}")

            if "action" in result and result["action"].output:
                print(f"\nDETAILED OUTPUT:")
                if isinstance(result["action"].output, dict):
                    for key, value in result["action"].output.items():
                        print(f"  {key}: {value}")
                else:
                    print(f"  {result['action'].output}")

            print("\n" + "=" * 60)

        except asyncio.TimeoutError:
            print("! Request timed out. Moving to next example.")
        except Exception as e:
            print(f"! Error: {e}")

    # Show final system status
    print("\n=== Final System Status ===")
    status = budget_system.get_budget_system_status()
    print(f"Memory items: {status['memory_summary']['short_term_count'] + status['memory_summary']['long_term_count']}")
    print(f"Total decisions: {status['decision_summary']['total_decisions']}")
    print(f"Total actions: {status['action_summary']['total_executions']}")
    print(f"Success rate: {status['action_summary']['success_rate']:.2f}")

    # Cleanup
    await budget_system.cleanup()
    print("\nDemo completed successfully!")


if __name__ == "__main__":
    load_dotenv()
    asyncio.run(demo_budget_analysis())
