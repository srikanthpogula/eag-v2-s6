"""
Budget Tracker Perception Layer - LLM-based perception and understanding
This layer handles input processing, natural language understanding, and context extraction
for budget-related queries using Google Gemini Flash 2.0.
"""

import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field, validator, ConfigDict
import google.generativeai as genai


class BudgetPerceptionResult(BaseModel):
    """Result from the budget perception layer with Pydantic validation"""

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    raw_input: str = Field(description="Original user input")
    processed_text: str = Field(description="Processed and cleaned text")
    intent: str = Field(description="Detected intent of the input")
    entities: Dict[str, Any] = Field(
        default_factory=dict, description="Extracted entities"
    )
    confidence: float = Field(
        ge=0.0, le=1.0, description="Confidence score between 0 and 1"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now, description="Processing timestamp"
    )
    context: Dict[str, Any] = Field(
        default_factory=dict, description="General context information"
    )
    budget_context: Dict[str, Any] = Field(
        default_factory=dict, description="Budget-specific context"
    )

    @validator("confidence")
    def validate_confidence(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        return v

    @validator("intent")
    def validate_intent(cls, v):
        valid_intents = [
            "analyze_income",
            "analyze_expenses",
            "calculate_savings",
            "compare_budget",
            "suggest_adjustments",
            "provide_summary",
            "request_clarification",
            "greeting_response",
            "unknown",
        ]
        if v not in valid_intents:
            raise ValueError(
                f"Invalid intent: {v}. Must be one of: {', '.join(valid_intents)}"
            )
        return v


class BudgetPerceptionLayer:
    """
    Budget-specific perception layer that processes input using Google Gemini Flash 2.0
    Handles budget-related text understanding, intent recognition, and entity extraction
    """

    def __init__(self):
        self.context_history = []
        self.max_context_length = 10
        self.budget_keywords = {
            "income": ["salary", "wage", "earnings", "income", "pay", "revenue"],
            "expense": ["expense", "cost", "spending", "bill", "payment", "outgoing"],
            "savings": ["savings", "save", "investment", "deposit", "emergency fund"],
            "budget": [
                "budget",
                "planning",
                "allocation",
                "distribution",
                "percentage",
            ],
            "analysis": ["analyze", "review", "compare", "evaluate", "assess"],
            "recommendation": ["suggest", "recommend", "advise", "propose", "tip"],
        }

        # Initialize Gemini
        self._initialize_gemini()

    def process_input(
        self,
        raw_input: str,
        context: Optional[Dict] = None,
        budget_context: Optional[Dict] = None,
    ) -> BudgetPerceptionResult:
        """
        Process raw input and extract meaningful information using Gemini

        Args:
            raw_input: The raw text input from user
            context: Optional context from previous interactions
            budget_context: Budget-specific context (income, expenses, etc.)

        Returns:
            BudgetPerceptionResult with processed information
        """
        try:
            # Use Gemini to process the input
            processed_text = self._clean_and_normalize(raw_input)
            intent, entities, confidence = self._process_with_gemini(
                raw_input, context, budget_context
            )

            # Update context history
            self._update_context(raw_input, intent)

            return BudgetPerceptionResult(
                raw_input=raw_input,
                processed_text=processed_text,
                intent=intent,
                entities=entities,
                confidence=confidence,
                timestamp=datetime.now(),
                context=context or {},
                budget_context=budget_context or {},
            )
        except Exception as e:
            # Fallback to rule-based processing if Gemini fails
            print(f"Gemini processing failed, using fallback: {e}")
            return self._fallback_processing(raw_input, context, budget_context)

    def _initialize_gemini(self):
        """Initialize Google Gemini API"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.0-flash-exp")
        print("Budget Perception Layer: Gemini Flash 2.0 initialized successfully")

    def _process_with_gemini(
        self,
        raw_input: str,
        context: Optional[Dict] = None,
        budget_context: Optional[Dict] = None,
    ) -> tuple:
        """
        Process input using Gemini Flash 2.0 with budget-specific understanding

        Returns:
            Tuple of (intent, entities, confidence)
        """
        # Build context for Gemini
        context_str = ""
        if context:
            context_str = f"General Context: {json.dumps(context)}\n"

        if budget_context:
            context_str += f"Budget Context: {json.dumps(budget_context)}\n"

        if self.context_history:
            recent_context = "\n".join(
                [
                    f"- {entry['text']} ({entry['intent']})"
                    for entry in self.context_history[-3:]
                ]
            )
            context_str += f"Recent interactions: {recent_context}\n"

        prompt = f"""
        Analyze the following budget-related user input and extract:
        1. Intent (one of: income_input, expense_input, budget_analysis, savings_calculation, 
           budget_comparison, recommendation_request, budget_question, budget_command, unknown)
        2. Entities (budget-related concepts: amounts, categories, timeframes, financial terms)
        3. Confidence score (0.0 to 1.0)
        
        {context_str}
        User input: "{raw_input}"
        
        Focus on budget and financial terminology. Extract:
        - Financial amounts (with currency if mentioned)
        - Budget categories (housing, food, transportation, etc.)
        - Time periods (monthly, yearly, etc.)
        - Financial actions (save, spend, invest, etc.)
        
        Respond with a JSON object in this exact format:
        {{
            "intent": "budget_analysis",
            "entities": {{
                "amounts": [50000, 15000],
                "categories": ["housing", "food"],
                "timeframe": "monthly",
                "currency": "INR",
                "actions": ["analyze", "compare"]
            }},
            "confidence": 0.85
        }}
        """

        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip())

            return (
                result.get("intent", "unknown"),
                result.get("entities", {}),
                float(result.get("confidence", 0.5)),
            )
        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
            intent, entities = self._fallback_intent_entities(raw_input)
            return intent, entities, 0.5  # Default confidence for fallback

    def _fallback_processing(
        self,
        raw_input: str,
        context: Optional[Dict] = None,
        budget_context: Optional[Dict] = None,
    ) -> BudgetPerceptionResult:
        """Fallback processing when Gemini is unavailable"""
        processed_text = self._clean_and_normalize(raw_input)
        intent, entities = self._fallback_intent_entities(raw_input)
        confidence = self._calculate_confidence(intent, entities)

        self._update_context(raw_input, intent)

        return BudgetPerceptionResult(
            raw_input=raw_input,
            processed_text=processed_text,
            intent=intent,
            entities=entities,
            confidence=confidence,
            timestamp=datetime.now(),
            context=context or {},
            budget_context=budget_context or {},
        )

    def _fallback_intent_entities(self, text: str) -> tuple:
        """Fallback intent and entity extraction for budget-related input"""
        intent = self._extract_budget_intent(text)
        entities = self._extract_budget_entities(text)
        return intent, entities

    def _extract_budget_intent(self, text: str) -> str:
        """Extract budget-specific intent from text"""
        text_lower = text.lower()

        if any(word in text_lower for word in ["income", "salary", "earn"]):
            return "analyze_income"
        elif any(word in text_lower for word in ["expense", "spend", "cost", "bill"]):
            return "analyze_expenses"
        elif any(word in text_lower for word in ["analyze", "review", "evaluate"]):
            return "provide_summary"
        elif any(word in text_lower for word in ["save", "savings", "invest"]):
            return "calculate_savings"
        elif any(word in text_lower for word in ["compare", "percentage", "ratio"]):
            return "compare_budget"
        elif any(word in text_lower for word in ["suggest", "recommend", "advise"]):
            return "suggest_adjustments"
        elif any(word in text_lower for word in ["budget", "plan", "allocate"]):
            return "provide_summary"
        elif "?" in text:
            return "request_clarification"
        else:
            return "unknown"

    def _extract_budget_entities(self, text: str) -> Dict[str, Any]:
        """Extract budget-specific entities from text"""
        entities = {}

        # Extract amounts (simple regex-like approach)
        import re

        amounts = re.findall(r"[\d,]+\.?\d*", text)
        if amounts:
            entities["amounts"] = [float(amount.replace(",", "")) for amount in amounts]

        # Extract budget categories
        categories = []
        for category, keywords in self.budget_keywords.items():
            if any(keyword in text.lower() for keyword in keywords):
                categories.append(category)
        if categories:
            entities["categories"] = categories

        # Extract currency
        if "rs" in text.lower() or "rupee" in text.lower() or "inr" in text.lower():
            entities["currency"] = "INR"
        elif "$" in text or "dollar" in text.lower():
            entities["currency"] = "USD"

        # Extract timeframe
        if any(word in text.lower() for word in ["monthly", "per month", "month"]):
            entities["timeframe"] = "monthly"
        elif any(word in text.lower() for word in ["yearly", "annual", "year"]):
            entities["timeframe"] = "yearly"

        return entities

    def _clean_and_normalize(self, text: str) -> str:
        """Clean and normalize input text"""
        return text.strip().lower()

    def _calculate_confidence(self, intent: str, entities: Dict) -> float:
        """Calculate confidence score for the perception result"""
        base_confidence = 0.6

        # Increase confidence based on entity extraction
        if entities:
            base_confidence += 0.1

        # Increase confidence for clear budget intents
        if intent != "unknown":
            base_confidence += 0.2

        # Increase confidence if amounts are detected
        if "amounts" in entities:
            base_confidence += 0.1

        return min(base_confidence, 1.0)

    def _update_context(self, input_text: str, intent: str):
        """Update context history for better understanding"""
        context_entry = {
            "text": input_text,
            "intent": intent,
            "timestamp": datetime.now(),
        }

        self.context_history.append(context_entry)

        # Keep only recent context
        if len(self.context_history) > self.max_context_length:
            self.context_history = self.context_history[-self.max_context_length :]

    def get_context_summary(self) -> str:
        """Get a summary of recent context for better understanding"""
        if not self.context_history:
            return "No previous budget context"

        recent_intents = [entry["intent"] for entry in self.context_history[-3:]]
        return f"Recent budget intents: {', '.join(recent_intents)}"


# Example usage and testing
if __name__ == "__main__":
    try:
        perception = BudgetPerceptionLayer()

        # Test cases
        test_inputs = [
            "I earn 50000 rupees per month",
            "My monthly expenses are rent: 15000, food: 8000, transport: 3000",
            "Can you analyze my budget and suggest improvements?",
            "How much should I save each month?",
            "Compare my spending with recommended percentages",
        ]

        print("=== Budget Perception Layer Testing with Gemini Flash 2.0 ===")
        for test_input in test_inputs:
            result = perception.process_input(test_input)
            print(f"\nInput: {result.raw_input}")
            print(f"Intent: {result.intent}")
            print(f"Entities: {result.entities}")
            print(f"Confidence: {result.confidence:.2f}")

        print(f"\nContext Summary: {perception.get_context_summary()}")

    except ValueError as e:
        print(f"Error: {e}")
        print("Please set the GEMINI_API_KEY environment variable")
    except Exception as e:
        print(f"Unexpected error: {e}")
