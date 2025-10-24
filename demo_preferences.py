"""
Quick Demo of Budget Preference Collection
This script demonstrates how to collect user preferences and generate personalized prompts.
"""

from budget_preferences import BudgetPreferenceCollector, create_preference_prompt


def demo_preference_collection():
    """Demo the preference collection system"""
    print("=== Budget Preference Collection Demo ===\n")

    collector = BudgetPreferenceCollector()

    # Try to load existing preferences
    if collector.load_preferences():
        print("+ Loaded existing preferences from file")
    else:
        print("No existing preferences found. Starting collection...")
        # For demo purposes, we'll use default preferences
        # In real usage, you would call: collector.collect_preferences()
        print("Using default preferences for demo")

    # Generate personalized prompt
    prompt = create_preference_prompt(collector.preferences)

    print("\n" + "=" * 80)
    print("GENERATED PERSONALIZED PROMPT:")
    print("=" * 80)
    print(prompt)

    print("\n" + "=" * 80)
    print("KEY FEATURES OF THE PREFERENCE SYSTEM:")
    print("=" * 80)
    print("""
1. CURRENCY SUPPORT: Multiple currencies (INR, USD, EUR, etc.)
2. DETAIL LEVELS: Simple to Comprehensive analysis depth
3. RISK TOLERANCE: Conservative, Moderate, Aggressive approaches
4. CATEGORY PRIORITIES: User-defined important vs flexible categories
5. FINANCIAL GOALS: Custom savings rates, emergency fund targets
6. COMMUNICATION STYLE: Preferred formats and notification frequency
7. ADVANCED FEATURES: Investment advice, tax considerations, retirement planning
8. CUSTOM RULES: User-defined budget constraints and rules
9. PERSISTENCE: Save/load preferences across sessions
10. PERSONALIZATION: Generate tailored prompts for AI analysis
    """)


if __name__ == "__main__":
    demo_preference_collection()
