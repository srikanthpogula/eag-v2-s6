"""
Interactive Budget Preference Collection
Run this script to collect your budget preferences interactively.
"""

from budget_preferences import BudgetPreferenceCollector


def main():
    """Interactive preference collection"""
    print("🎯 Welcome to Budget Tracker Preference Collection!")
    print("This will help personalize your budget analysis experience.\n")

    collector = BudgetPreferenceCollector()

    # Try to load existing preferences
    if collector.load_preferences():
        print("✓ Found existing preferences!")
        print("Would you like to:")
        print("1. Use existing preferences")
        print("2. Update preferences")
        print("3. Start fresh")

        choice = input("Enter choice (1-3) [default: 1]: ").strip()

        if choice == "2":
            print("\nUpdating preferences...")
            collector.collect_preferences()
            collector.save_preferences()
        elif choice == "3":
            print("\nStarting fresh...")
            collector.collect_preferences()
            collector.save_preferences()
        else:
            print("Using existing preferences.")
    else:
        print("No existing preferences found. Let's collect them!")
        collector.collect_preferences()
        collector.save_preferences()

    print("\n🎉 Preference setup complete!")
    print("You can now run the personalized budget system:")
    print("  uv run personalized_main.py")

    # Show a preview of the generated prompt
    from budget_preferences import create_preference_prompt

    prompt = create_preference_prompt(collector.preferences)

    print("\n" + "=" * 60)
    print("PERSONALIZED PROMPT PREVIEW:")
    print("=" * 60)
    print(prompt[:500] + "..." if len(prompt) > 500 else prompt)


if __name__ == "__main__":
    main()
