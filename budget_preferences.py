"""
Budget Tracker User Preferences Collection
This module collects user preferences before starting the agentic flow
to personalize the budget analysis and recommendations.
"""

import json
from typing import List
from enum import Enum
from pydantic import BaseModel, Field, validator, ConfigDict


class CurrencyType(str, Enum):
    """Supported currency types"""

    INR = "INR"
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    CAD = "CAD"
    AUD = "AUD"


class DetailLevel(str, Enum):
    """Detail level preferences"""

    SIMPLE = "simple"
    MODERATE = "moderate"
    DETAILED = "detailed"
    COMPREHENSIVE = "comprehensive"


class RiskTolerance(str, Enum):
    """Risk tolerance levels"""

    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


class BudgetPreferences(BaseModel):
    """User budget preferences with Pydantic validation"""

    model_config = ConfigDict(
        use_enum_values=True, validate_assignment=True, extra="forbid"
    )

    # Basic Information
    currency: CurrencyType = Field(
        default=CurrencyType.INR, description="User's preferred currency"
    )
    monthly_income_range: str = Field(
        default="not_specified", description="Monthly income range category"
    )

    # Analysis Preferences
    detail_level: DetailLevel = Field(
        default=DetailLevel.MODERATE, description="Level of detail in budget analysis"
    )
    risk_tolerance: RiskTolerance = Field(
        default=RiskTolerance.MODERATE,
        description="User's risk tolerance for financial advice",
    )
    analysis_frequency: str = Field(
        default="monthly", description="How often to perform budget analysis"
    )

    # Budget Categories (user-defined priorities)
    priority_categories: List[str] = Field(
        default_factory=lambda: ["housing", "food", "savings"],
        max_length=5,
        description="Up to 5 priority expense categories",
    )
    flexible_categories: List[str] = Field(
        default_factory=lambda: ["entertainment", "shopping"],
        description="Categories that can be easily adjusted",
    )

    # Goals and Constraints
    savings_goal_percentage: float = Field(
        default=20.0,
        ge=5.0,
        le=50.0,
        description="Target savings rate as percentage of income",
    )
    emergency_fund_months: int = Field(
        default=6, ge=3, le=12, description="Months of expenses for emergency fund"
    )
    debt_payoff_priority: bool = Field(
        default=True, description="Whether to prioritize debt repayment"
    )

    # Communication Preferences
    notification_frequency: str = Field(
        default="weekly", description="How often to send budget updates"
    )
    preferred_format: str = Field(
        default="text", description="Preferred format for budget reports"
    )
    language_preference: str = Field(
        default="english", description="Preferred language for communication"
    )

    # Advanced Preferences
    include_investment_advice: bool = Field(
        default=False, description="Include investment advice in analysis"
    )
    include_tax_considerations: bool = Field(
        default=False, description="Include tax considerations in analysis"
    )
    include_retirement_planning: bool = Field(
        default=False, description="Include retirement planning advice"
    )

    # Custom Rules
    custom_budget_rules: List[str] = Field(
        default_factory=list, description="User-defined budget rules and constraints"
    )
    excluded_categories: List[str] = Field(
        default_factory=list, description="Categories to ignore in analysis"
    )

    @validator("monthly_income_range")
    def validate_income_range(cls, v):
        valid_ranges = [
            "under_25000",
            "25000-50000",
            "50000-100000",
            "100000-200000",
            "200000-500000",
            "over_500000",
            "prefer_not_to_say",
            "not_specified",
        ]
        if v not in valid_ranges:
            raise ValueError(f"Income range must be one of: {', '.join(valid_ranges)}")
        return v

    @validator("analysis_frequency")
    def validate_analysis_frequency(cls, v):
        valid_frequencies = ["weekly", "monthly", "quarterly"]
        if v not in valid_frequencies:
            raise ValueError(
                f"Analysis frequency must be one of: {', '.join(valid_frequencies)}"
            )
        return v

    @validator("notification_frequency")
    def validate_notification_frequency(cls, v):
        valid_frequencies = ["daily", "weekly", "monthly", "only_when_issues"]
        if v not in valid_frequencies:
            raise ValueError(
                f"Notification frequency must be one of: {', '.join(valid_frequencies)}"
            )
        return v

    @validator("preferred_format")
    def validate_preferred_format(cls, v):
        valid_formats = ["text", "table", "chart", "detailed_report"]
        if v not in valid_formats:
            raise ValueError(
                f"Preferred format must be one of: {', '.join(valid_formats)}"
            )
        return v

    @validator("priority_categories")
    def validate_priority_categories(cls, v):
        valid_categories = [
            "housing",
            "food",
            "transportation",
            "healthcare",
            "utilities",
            "savings",
            "debt_payment",
            "entertainment",
            "shopping",
            "education",
            "insurance",
            "personal_care",
            "travel",
            "gifts",
            "charity",
        ]
        for category in v:
            if category not in valid_categories:
                raise ValueError(
                    f"Invalid priority category: {category}. Must be one of: {', '.join(valid_categories)}"
                )
        return v

    @validator("flexible_categories")
    def validate_flexible_categories(cls, v):
        valid_categories = [
            "housing",
            "food",
            "transportation",
            "healthcare",
            "utilities",
            "savings",
            "debt_payment",
            "entertainment",
            "shopping",
            "education",
            "insurance",
            "personal_care",
            "travel",
            "gifts",
            "charity",
        ]
        for category in v:
            if category not in valid_categories:
                raise ValueError(
                    f"Invalid flexible category: {category}. Must be one of: {', '.join(valid_categories)}"
                )
        return v

    def model_dump_json(self, **kwargs) -> str:
        """Custom JSON serialization with proper enum handling"""
        return json.dumps(self.model_dump(**kwargs), indent=2)

    @classmethod
    def model_validate_json(cls, json_data: str) -> "BudgetPreferences":
        """Custom JSON deserialization"""
        data = json.loads(json_data)
        return cls.model_validate(data)


class BudgetPreferenceCollector:
    """Collects user preferences for budget tracking"""

    def __init__(self):
        self.preferences = BudgetPreferences()
        self.collection_complete = False

    def collect_preferences(self) -> BudgetPreferences:
        """Interactive preference collection"""
        print("=== Budget Tracker Preference Collection ===")
        print("Let's personalize your budget tracking experience!\n")

        # Basic Information
        self._collect_basic_info()

        # Analysis Preferences
        self._collect_analysis_preferences()

        # Budget Categories
        self._collect_category_preferences()

        # Goals and Constraints
        self._collect_goals_and_constraints()

        # Communication Preferences
        self._collect_communication_preferences()

        # Advanced Preferences
        self._collect_advanced_preferences()

        # Custom Rules
        self._collect_custom_rules()

        self.collection_complete = True

        print("\n=== Preference Collection Complete ===")
        self._display_summary()

        return self.preferences

    def _collect_basic_info(self):
        """Collect basic user information"""
        print("1. BASIC INFORMATION")
        print("-" * 30)

        # Currency
        print("What currency do you use?")
        for i, currency in enumerate(CurrencyType, 1):
            print(f"{i}. {currency.value}")

        while True:
            try:
                choice = input("Enter choice (1-6) [default: 1 for INR]: ").strip()
                if not choice:
                    choice = "1"
                currency_index = int(choice) - 1
                if 0 <= currency_index < len(CurrencyType):
                    self.preferences.currency = list(CurrencyType)[currency_index]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")

        # Income Range
        print("\nWhat's your approximate monthly income range?")
        income_ranges = [
            "under_25000",
            "25000-50000",
            "50000-100000",
            "100000-200000",
            "200000-500000",
            "over_500000",
            "prefer_not_to_say",
        ]

        for i, range_val in enumerate(income_ranges, 1):
            display_range = range_val.replace("_", " ").replace("-", " - ").title()
            print(f"{i}. {display_range}")

        while True:
            try:
                choice = input("Enter choice (1-7) [default: 2]: ").strip()
                if not choice:
                    choice = "2"
                income_index = int(choice) - 1
                if 0 <= income_index < len(income_ranges):
                    self.preferences.monthly_income_range = income_ranges[income_index]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")

        print()

    def _collect_analysis_preferences(self):
        """Collect analysis preferences"""
        print("2. ANALYSIS PREFERENCES")
        print("-" * 30)

        # Detail Level
        print("How detailed would you like your budget analysis?")
        for i, level in enumerate(DetailLevel, 1):
            descriptions = {
                "simple": "Basic summaries and key metrics",
                "moderate": "Detailed breakdowns with recommendations",
                "detailed": "Comprehensive analysis with multiple perspectives",
                "comprehensive": "Full financial health assessment with projections",
            }
            print(f"{i}. {level.value.title()} - {descriptions[level.value]}")

        while True:
            try:
                choice = input("Enter choice (1-4) [default: 2]: ").strip()
                if not choice:
                    choice = "2"
                detail_index = int(choice) - 1
                if 0 <= detail_index < len(DetailLevel):
                    self.preferences.detail_level = list(DetailLevel)[detail_index]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")

        # Risk Tolerance
        print("\nWhat's your risk tolerance for financial advice?")
        risk_descriptions = {
            "conservative": "Safe, traditional approaches",
            "moderate": "Balanced risk-reward strategies",
            "aggressive": "Higher risk, potentially higher reward",
        }

        for i, risk in enumerate(RiskTolerance, 1):
            print(f"{i}. {risk.value.title()} - {risk_descriptions[risk.value]}")

        while True:
            try:
                choice = input("Enter choice (1-3) [default: 2]: ").strip()
                if not choice:
                    choice = "2"
                risk_index = int(choice) - 1
                if 0 <= risk_index < len(RiskTolerance):
                    self.preferences.risk_tolerance = list(RiskTolerance)[risk_index]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")

        # Analysis Frequency
        print("\nHow often would you like budget analysis?")
        frequencies = ["weekly", "monthly", "quarterly"]
        for i, freq in enumerate(frequencies, 1):
            print(f"{i}. {freq.title()}")

        while True:
            try:
                choice = input("Enter choice (1-3) [default: 2]: ").strip()
                if not choice:
                    choice = "2"
                freq_index = int(choice) - 1
                if 0 <= freq_index < len(frequencies):
                    self.preferences.analysis_frequency = frequencies[freq_index]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")

        print()

    def _collect_category_preferences(self):
        """Collect budget category preferences"""
        print("3. BUDGET CATEGORY PREFERENCES")
        print("-" * 30)

        # Priority Categories
        print("Which expense categories are most important to you? (Select up to 5)")
        categories = [
            "housing",
            "food",
            "transportation",
            "healthcare",
            "utilities",
            "savings",
            "debt_payment",
            "entertainment",
            "shopping",
            "education",
            "insurance",
            "personal_care",
            "travel",
            "gifts",
            "charity",
        ]

        for i, category in enumerate(categories, 1):
            print(f"{i}. {category.replace('_', ' ').title()}")

        print("Enter numbers separated by commas (e.g., 1,3,6) [default: 1,2,6]:")
        while True:
            try:
                choice = input().strip()
                if not choice:
                    choice = "1,2,6"  # housing, food, savings

                selected_indices = [int(x.strip()) - 1 for x in choice.split(",")]
                if all(0 <= idx < len(categories) for idx in selected_indices):
                    self.preferences.priority_categories = [
                        categories[idx] for idx in selected_indices[:5]
                    ]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter valid numbers separated by commas.")

        # Flexible Categories
        print("\nWhich categories are most flexible for budget adjustments?")
        print("Enter numbers separated by commas (e.g., 8,9) [default: 8,9]:")
        while True:
            try:
                choice = input().strip()
                if not choice:
                    choice = "8,9"  # entertainment, shopping

                selected_indices = [int(x.strip()) - 1 for x in choice.split(",")]
                if all(0 <= idx < len(categories) for idx in selected_indices):
                    self.preferences.flexible_categories = [
                        categories[idx] for idx in selected_indices
                    ]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter valid numbers separated by commas.")

        print()

    def _collect_goals_and_constraints(self):
        """Collect financial goals and constraints"""
        print("4. FINANCIAL GOALS & CONSTRAINTS")
        print("-" * 30)

        # Savings Goal
        print("What's your target savings rate? (percentage of income)")
        while True:
            try:
                choice = input("Enter percentage (5-50) [default: 20]: ").strip()
                if not choice:
                    choice = "20"
                savings_rate = float(choice)
                if 5 <= savings_rate <= 50:
                    self.preferences.savings_goal_percentage = savings_rate
                    break
                else:
                    print("Please enter a percentage between 5 and 50.")
            except ValueError:
                print("Please enter a valid number.")

        # Emergency Fund
        print("\nHow many months of expenses should your emergency fund cover?")
        while True:
            try:
                choice = input("Enter months (3-12) [default: 6]: ").strip()
                if not choice:
                    choice = "6"
                emergency_months = int(choice)
                if 3 <= emergency_months <= 12:
                    self.preferences.emergency_fund_months = emergency_months
                    break
                else:
                    print("Please enter between 3 and 12 months.")
            except ValueError:
                print("Please enter a valid number.")

        # Debt Priority
        print("\nDo you want to prioritize debt repayment?")
        debt_choice = input("Yes/No [default: Yes]: ").strip().lower()
        self.preferences.debt_payoff_priority = debt_choice in ["", "yes", "y", "true"]

        print()

    def _collect_communication_preferences(self):
        """Collect communication preferences"""
        print("5. COMMUNICATION PREFERENCES")
        print("-" * 30)

        # Notification Frequency
        print("How often would you like budget updates?")
        frequencies = ["daily", "weekly", "monthly", "only_when_issues"]
        for i, freq in enumerate(frequencies, 1):
            print(f"{i}. {freq.replace('_', ' ').title()}")

        while True:
            try:
                choice = input("Enter choice (1-4) [default: 2]: ").strip()
                if not choice:
                    choice = "2"
                freq_index = int(choice) - 1
                if 0 <= freq_index < len(frequencies):
                    self.preferences.notification_frequency = frequencies[freq_index]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")

        # Preferred Format
        print("\nWhat format do you prefer for budget reports?")
        formats = ["text", "table", "chart", "detailed_report"]
        for i, fmt in enumerate(formats, 1):
            print(f"{i}. {fmt.replace('_', ' ').title()}")

        while True:
            try:
                choice = input("Enter choice (1-4) [default: 1]: ").strip()
                if not choice:
                    choice = "1"
                fmt_index = int(choice) - 1
                if 0 <= fmt_index < len(formats):
                    self.preferences.preferred_format = formats[fmt_index]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")

        print()

    def _collect_advanced_preferences(self):
        """Collect advanced preferences"""
        print("6. ADVANCED PREFERENCES")
        print("-" * 30)

        # Investment Advice
        investment_choice = (
            input("Include investment advice? Yes/No [default: No]: ").strip().lower()
        )
        self.preferences.include_investment_advice = investment_choice in [
            "yes",
            "y",
            "true",
        ]

        # Tax Considerations
        tax_choice = (
            input("Include tax considerations? Yes/No [default: No]: ").strip().lower()
        )
        self.preferences.include_tax_considerations = tax_choice in ["yes", "y", "true"]

        # Retirement Planning
        retirement_choice = (
            input("Include retirement planning? Yes/No [default: No]: ").strip().lower()
        )
        self.preferences.include_retirement_planning = retirement_choice in [
            "yes",
            "y",
            "true",
        ]

        print()

    def _collect_custom_rules(self):
        """Collect custom budget rules"""
        print("7. CUSTOM BUDGET RULES")
        print("-" * 30)

        print("Do you have any specific budget rules or constraints?")
        print("Examples:")
        print("- 'Never spend more than 30% on housing'")
        print("- 'Always save 20% before spending'")
        print("- 'Limit dining out to 2 times per week'")

        custom_rules = []
        while True:
            rule = input("Enter a rule (or press Enter to finish): ").strip()
            if not rule:
                break
            custom_rules.append(rule)

        self.preferences.custom_budget_rules = custom_rules

        print()

    def _display_summary(self):
        """Display collected preferences summary"""
        print("Your Budget Preferences:")
        print("=" * 50)
        print(f"Currency: {self.preferences.currency.value}")
        print(
            f"Income Range: {self.preferences.monthly_income_range.replace('_', ' ').title()}"
        )
        print(f"Detail Level: {self.preferences.detail_level.value.title()}")
        print(f"Risk Tolerance: {self.preferences.risk_tolerance.value.title()}")
        print(f"Analysis Frequency: {self.preferences.analysis_frequency.title()}")
        print(f"Priority Categories: {', '.join(self.preferences.priority_categories)}")
        print(f"Flexible Categories: {', '.join(self.preferences.flexible_categories)}")
        print(f"Savings Goal: {self.preferences.savings_goal_percentage}%")
        print(f"Emergency Fund: {self.preferences.emergency_fund_months} months")
        print(
            f"Debt Priority: {'Yes' if self.preferences.debt_payoff_priority else 'No'}"
        )
        print(
            f"Notification Frequency: {self.preferences.notification_frequency.replace('_', ' ').title()}"
        )
        print(
            f"Preferred Format: {self.preferences.preferred_format.replace('_', ' ').title()}"
        )

        if self.preferences.custom_budget_rules:
            print(
                f"Custom Rules: {len(self.preferences.custom_budget_rules)} rules defined"
            )

        print("=" * 50)

    def save_preferences(self, filename: str = "budget_preferences.json"):
        """Save preferences to file using Pydantic serialization"""
        try:
            with open(filename, "w") as f:
                f.write(self.preferences.model_dump_json())
            print(f"Preferences saved to {filename}")
        except Exception as e:
            print(f"Error saving preferences: {e}")

    def load_preferences(self, filename: str = "budget_preferences.json") -> bool:
        """Load preferences from file using Pydantic validation"""
        try:
            with open(filename, "r") as f:
                json_data = f.read()

            self.preferences = BudgetPreferences.model_validate_json(json_data)
            self.collection_complete = True
            print(f"Preferences loaded from {filename}")
            return True

        except FileNotFoundError:
            print(f"Preferences file {filename} not found")
            return False
        except Exception as e:
            print(f"Error loading preferences: {e}")
            return False


def create_preference_prompt(preferences: BudgetPreferences) -> str:
    """Create a personalized prompt based on user preferences"""

    prompt = f"""
You are a personalized budget analysis assistant with the following user preferences:

BASIC INFORMATION:
- Currency: {preferences.currency}
- Income Range: {preferences.monthly_income_range.replace("_", " ").title()}
- Detail Level: {preferences.detail_level.title()}
- Risk Tolerance: {preferences.risk_tolerance.title()}

BUDGET PRIORITIES:
- Priority Categories: {", ".join(preferences.priority_categories)}
- Flexible Categories: {", ".join(preferences.flexible_categories)}
- Target Savings Rate: {preferences.savings_goal_percentage}%
- Emergency Fund Goal: {preferences.emergency_fund_months} months of expenses

COMMUNICATION STYLE:
- Analysis Frequency: {preferences.analysis_frequency}
- Preferred Format: {preferences.preferred_format.replace("_", " ").title()}
- Notification Frequency: {preferences.notification_frequency.replace("_", " ").title()}

ADVANCED FEATURES:
- Investment Advice: {"Include" if preferences.include_investment_advice else "Do not include"}
- Tax Considerations: {"Include" if preferences.include_tax_considerations else "Do not include"}
- Retirement Planning: {"Include" if preferences.include_retirement_planning else "Do not include"}

CUSTOM RULES:
"""

    if preferences.custom_budget_rules:
        for rule in preferences.custom_budget_rules:
            prompt += f"- {rule}\n"
    else:
        prompt += "- No custom rules defined\n"

    prompt += f"""
ANALYSIS GUIDELINES:
1. Always consider the user's risk tolerance ({preferences.risk_tolerance}) when making recommendations
2. Prioritize the user's specified categories: {", ".join(preferences.priority_categories)}
3. Provide analysis at the {preferences.detail_level} level of detail
4. Use {preferences.currency} as the currency for all calculations
5. Aim for {preferences.savings_goal_percentage}% savings rate in recommendations
6. Consider {preferences.emergency_fund_months}-month emergency fund as a goal
7. Format responses according to {preferences.preferred_format} preference
8. Focus on actionable advice that aligns with the user's financial goals

When analyzing budgets, always:
- Reference the user's priority categories first
- Suggest adjustments in flexible categories when needed
- Provide specific {preferences.currency} amounts
- Consider the user's risk tolerance in all recommendations
- Include relevant custom rules in analysis
"""

    return prompt


# Example usage and testing
if __name__ == "__main__":
    collector = BudgetPreferenceCollector()

    # Try to load existing preferences
    if not collector.load_preferences():
        # If no existing preferences, collect new ones
        preferences = collector.collect_preferences()
        collector.save_preferences()

    # Generate personalized prompt
    prompt = create_preference_prompt(collector.preferences)
    print("\n" + "=" * 80)
    print("GENERATED PERSONALIZED PROMPT:")
    print("=" * 80)
    print(prompt)
