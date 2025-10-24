"""
Interactive Budget Analysis Demo
This script demonstrates how to use the Pydantic-powered budget analysis tool
with your saved preferences for detailed financial analysis.
"""

import asyncio
from dotenv import load_dotenv
from personalized_main import PersonalizedBudgetCognitiveArchitecture


async def interactive_budget_analysis():
    """Interactive budget analysis session"""
    print("=== Interactive Budget Analysis Tool ===")
    print("Powered by Pydantic + Gemini Flash 2.0 + 4 Cognitive Layers")
    print("=" * 60)

    # Initialize the system
    budget_system = PersonalizedBudgetCognitiveArchitecture()

    # Setup preferences (will load from budget_preferences.json)
    print("Loading your saved preferences...")
    await budget_system.setup_user_preferences(
        skip_collection=True
    )  # Skip interactive collection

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
    print("READY FOR BUDGET ANALYSIS!")
    print("=" * 60)
    print("Enter your budget information or questions below.")
    print("Type 'quit' to exit, 'help' for examples.")
    print()

    while True:
        try:
            user_input = input("Your budget input: ").strip()

            if user_input.lower() in ["quit", "exit", "q"]:
                print("Thanks for using the Budget Analysis Tool!")
                break
            elif user_input.lower() == "help":
                print_help_examples()
                continue
            elif not user_input:
                continue

            print(f"\nProcessing: '{user_input}'")
            print("-" * 50)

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
            print("! Request timed out. Please try again.")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"! Error: {e}")

    # Cleanup
    await budget_system.cleanup()


def print_help_examples():
    """Print example inputs for the budget analysis tool"""
    print("\n📝 EXAMPLE INPUTS:")
    print("=" * 40)
    print("INCOME INPUT:")
    print("  • 'I earn 75,000 rupees per month from salary'")
    print("  • 'My monthly income is 50,000 from job and 15,000 from freelance'")
    print()
    print("EXPENSE INPUT:")
    print("  • 'My monthly expenses: rent 25,000, groceries 12,000, transport 5,000'")
    print("  • 'I spend 30,000 on housing, 8,000 on food, 3,000 on entertainment'")
    print()
    print("ANALYSIS REQUESTS:")
    print("  • 'Can you analyze my budget and tell me how much I'm saving?'")
    print("  • 'Compare my spending with recommended guidelines'")
    print("  • 'Suggest ways to improve my budget'")
    print("  • 'What's my savings rate?'")
    print()
    print("SPECIFIC QUESTIONS:")
    print("  • 'Is my housing cost too high?'")
    print("  • 'How can I save more money?'")
    print("  • 'Should I invest more or pay off debt?'")
    print("=" * 40)


if __name__ == "__main__":
    load_dotenv()
    asyncio.run(interactive_budget_analysis())
