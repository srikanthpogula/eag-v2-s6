"""
Budget Tracker Memory Layer - Knowledge storage and retrieval system
This layer handles budget-specific memory management including financial data,
user preferences, spending patterns, and historical budget analysis.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from collections import defaultdict
import hashlib
from pydantic import BaseModel, Field, validator, ConfigDict


class BudgetMemoryItem(BaseModel):
    """Individual budget memory item with Pydantic validation"""

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(description="Unique identifier for the memory item")
    content: str = Field(description="Main content of the memory")
    memory_type: str = Field(
        description="Type of memory: income, expense, savings, analysis, preference, pattern"
    )
    importance: float = Field(
        ge=0.0, le=1.0, description="Importance score between 0.0 and 1.0"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now, description="When the memory was created"
    )
    access_count: int = Field(
        default=0, ge=0, description="Number of times this memory has been accessed"
    )
    last_accessed: Optional[datetime] = Field(
        default=None, description="When this memory was last accessed"
    )
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional metadata"
    )
    financial_data: Dict[str, Any] = Field(
        default_factory=dict, description="Budget-specific financial data"
    )

    @validator("memory_type")
    def validate_memory_type(cls, v):
        valid_types = [
            "income",
            "expense",
            "savings",
            "analysis",
            "preference",
            "pattern",
            "context",
        ]
        if v not in valid_types:
            raise ValueError(
                f"Invalid memory type: {v}. Must be one of: {', '.join(valid_types)}"
            )
        return v

    @validator("importance")
    def validate_importance(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("Importance must be between 0.0 and 1.0")
        return v


class BudgetMemoryQuery(BaseModel):
    """Query for budget memory retrieval with Pydantic validation"""

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    query_text: str = Field(description="Text to search for in memories")
    memory_types: List[str] = Field(
        default_factory=list, description="Types of memories to search"
    )
    min_importance: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Minimum importance threshold"
    )
    max_results: int = Field(
        default=10, ge=1, le=100, description="Maximum number of results to return"
    )
    time_range: Optional[Tuple[datetime, datetime]] = Field(
        default=None, description="Time range filter"
    )
    budget_category: Optional[str] = Field(
        default=None, description="Budget category filter"
    )
    tags: List[str] = Field(default_factory=list, description="Required tags")

    @validator("memory_types")
    def validate_memory_types(cls, v):
        valid_types = [
            "income",
            "expense",
            "savings",
            "analysis",
            "preference",
            "pattern",
            "context",
        ]
        for memory_type in v:
            if memory_type not in valid_types:
                raise ValueError(
                    f"Invalid memory type: {memory_type}. Must be one of: {', '.join(valid_types)}"
                )
        return v

    @validator("budget_category")
    def validate_budget_category(cls, v):
        if v is not None:
            valid_categories = [
                "income",
                "expense",
                "savings",
                "analysis",
                "preference",
                "pattern",
                "context",
            ]
            if v not in valid_categories:
                raise ValueError(
                    f"Invalid budget category: {v}. Must be one of: {', '.join(valid_categories)}"
                )
        return v


class BudgetMemoryLayer:
    """
    Budget-specific memory layer that manages different types of financial memory
    Includes short-term, long-term, and working memory for budget data
    """

    def __init__(self, max_short_term: int = 100, max_working: int = 20):
        self.short_term_memory: List[BudgetMemoryItem] = []
        self.long_term_memory: Dict[str, BudgetMemoryItem] = {}
        self.working_memory: List[BudgetMemoryItem] = []

        self.max_short_term = max_short_term
        self.max_working = max_working

        # Budget-specific memory statistics
        self.stats = {
            "total_stored": 0,
            "total_retrieved": 0,
            "forgotten_items": 0,
            "income_records": 0,
            "expense_records": 0,
            "analysis_records": 0,
        }

        # Initialize with budget knowledge
        self._initialize_budget_knowledge()

    def store(
        self,
        content: str,
        memory_type: str,
        importance: float = 0.5,
        tags: List[str] = None,
        metadata: Dict[str, Any] = None,
        financial_data: Dict[str, Any] = None,
    ) -> str:
        """
        Store budget information in memory

        Args:
            content: The information to store
            memory_type: Type of memory ('income', 'expense', 'savings', 'analysis', 'preference', 'pattern')
            importance: Importance level (0.0 to 1.0)
            tags: Optional tags for categorization
            metadata: Optional metadata
            financial_data: Budget-specific financial data

        Returns:
            Memory ID for retrieval
        """
        memory_id = self._generate_id(content, memory_type)

        # Check if already exists
        if memory_id in self.long_term_memory:
            existing = self.long_term_memory[memory_id]
            existing.access_count += 1
            existing.last_accessed = datetime.now()
            return memory_id

        memory_item = BudgetMemoryItem(
            id=memory_id,
            content=content,
            memory_type=memory_type,
            importance=importance,
            timestamp=datetime.now(),
            tags=tags or [],
            metadata=metadata or {},
            financial_data=financial_data or {},
        )

        # Store in appropriate memory based on importance and type
        if importance >= 0.7 or memory_type in ["income", "expense", "analysis"]:
            self.long_term_memory[memory_id] = memory_item
        else:
            self.short_term_memory.append(memory_item)
            self._manage_short_term_capacity()

        # Update budget-specific stats
        self.stats["total_stored"] += 1
        if memory_type == "income":
            self.stats["income_records"] += 1
        elif memory_type == "expense":
            self.stats["expense_records"] += 1
        elif memory_type == "analysis":
            self.stats["analysis_records"] += 1

        return memory_id

    def store_income_data(
        self, income_sources: Dict[str, float], total_income: float
    ) -> str:
        """Store income data in memory"""
        content = f"Income sources: {income_sources}, Total: {total_income}"
        financial_data = {
            "income_sources": income_sources,
            "total_income": total_income,
            "data_type": "income",
        }
        return self.store(
            content,
            "income",
            0.9,
            ["financial", "income"],
            financial_data=financial_data,
        )

    def store_expense_data(
        self, categorized_expenses: Dict[str, List], category_totals: Dict[str, float]
    ) -> str:
        """Store expense data in memory"""
        content = f"Expenses: {category_totals}"
        financial_data = {
            "categorized_expenses": categorized_expenses,
            "category_totals": category_totals,
            "data_type": "expense",
        }
        return self.store(
            content,
            "expense",
            0.9,
            ["financial", "expense"],
            financial_data=financial_data,
        )

    def store_analysis_result(self, analysis_type: str, result: Dict[str, Any]) -> str:
        """Store budget analysis results"""
        content = f"{analysis_type} analysis: {result}"
        financial_data = {
            "analysis_type": analysis_type,
            "result": result,
            "data_type": "analysis",
        }
        return self.store(
            content,
            "analysis",
            0.8,
            ["financial", "analysis"],
            financial_data=financial_data,
        )

    def retrieve(self, query: BudgetMemoryQuery) -> List[BudgetMemoryItem]:
        """
        Retrieve budget memories based on query

        Args:
            query: BudgetMemoryQuery object with search parameters

        Returns:
            List of matching BudgetMemoryItem objects
        """
        candidates = []

        # Search in all memory types
        for memory_item in self.short_term_memory + list(
            self.long_term_memory.values()
        ):
            if self._matches_query(memory_item, query):
                candidates.append(memory_item)

        # Sort by relevance and importance
        candidates.sort(key=lambda x: (x.importance, x.access_count), reverse=True)

        # Update access statistics
        for item in candidates[: query.max_results]:
            item.access_count += 1
            item.last_accessed = datetime.now()

        self.stats["total_retrieved"] += len(candidates[: query.max_results])
        return candidates[: query.max_results]

    def retrieve_income_history(self, limit: int = 5) -> List[BudgetMemoryItem]:
        """Retrieve recent income records"""
        query = BudgetMemoryQuery(
            query_text="income", memory_types=["income"], max_results=limit
        )
        return self.retrieve(query)

    def retrieve_expense_history(self, limit: int = 5) -> List[BudgetMemoryItem]:
        """Retrieve recent expense records"""
        query = BudgetMemoryQuery(
            query_text="expense", memory_types=["expense"], max_results=limit
        )
        return self.retrieve(query)

    def retrieve_analysis_history(
        self, analysis_type: str = None
    ) -> List[BudgetMemoryItem]:
        """Retrieve analysis history"""
        query = BudgetMemoryQuery(
            query_text=analysis_type or "analysis",
            memory_types=["analysis"],
            max_results=10,
        )
        return self.retrieve(query)

    def update_working_memory(self, items: List[BudgetMemoryItem]):
        """Update working memory with current budget context"""
        self.working_memory = items[: self.max_working]

    def get_budget_summary(self) -> Dict[str, Any]:
        """Get summary of budget memory state"""
        return {
            "short_term_count": len(self.short_term_memory),
            "long_term_count": len(self.long_term_memory),
            "working_memory_count": len(self.working_memory),
            "stats": self.stats.copy(),
            "memory_types": self._get_memory_type_distribution(),
            "recent_income": self._get_recent_financial_data("income"),
            "recent_expenses": self._get_recent_financial_data("expense"),
        }

    def _initialize_budget_knowledge(self):
        """Initialize the system with budget knowledge"""
        budget_knowledge = [
            (
                "50/30/20 budget rule: 50% needs, 30% wants, 20% savings",
                "preference",
                0.9,
                ["budget", "rule"],
            ),
            (
                "Emergency fund should be 3-6 months of expenses",
                "preference",
                0.9,
                ["emergency", "savings"],
            ),
            (
                "Housing should not exceed 30% of income",
                "preference",
                0.8,
                ["housing", "percentage"],
            ),
            (
                "Food expenses typically 10-15% of income",
                "preference",
                0.7,
                ["food", "percentage"],
            ),
            (
                "Transportation usually 10-15% of income",
                "preference",
                0.7,
                ["transport", "percentage"],
            ),
        ]

        for content, memory_type, importance, tags in budget_knowledge:
            self.store(content, memory_type, importance, tags)

    def _generate_id(self, content: str, memory_type: str) -> str:
        """Generate unique ID for memory item"""
        combined = f"{content}_{memory_type}_{datetime.now().isoformat()}"
        return hashlib.md5(combined.encode()).hexdigest()[:12]

    def _matches_query(self, item: BudgetMemoryItem, query: BudgetMemoryQuery) -> bool:
        """Check if memory item matches query criteria"""
        # Check memory type filter
        if query.memory_types and item.memory_type not in query.memory_types:
            return False

        # Check importance threshold
        if item.importance < query.min_importance:
            return False

        # Check time range
        if query.time_range:
            start_time, end_time = query.time_range
            if not (start_time <= item.timestamp <= end_time):
                return False

        # Check budget category
        if query.budget_category and query.budget_category not in item.tags:
            return False

        # Simple text matching (in real implementation, use semantic search)
        query_lower = query.query_text.lower()
        content_lower = item.content.lower()

        return query_lower in content_lower or any(
            tag.lower() in query_lower for tag in item.tags
        )

    def _manage_short_term_capacity(self):
        """Manage short-term memory capacity"""
        if len(self.short_term_memory) > self.max_short_term:
            # Remove least important and least accessed items
            self.short_term_memory.sort(key=lambda x: (x.importance, x.access_count))
            items_to_remove = len(self.short_term_memory) - self.max_short_term
            self.short_term_memory = self.short_term_memory[items_to_remove:]

    def _get_memory_type_distribution(self) -> Dict[str, int]:
        """Get distribution of memory types"""
        distribution = defaultdict(int)

        for item in self.short_term_memory + list(self.long_term_memory.values()):
            distribution[item.memory_type] += 1

        return dict(distribution)

    def _get_recent_financial_data(self, data_type: str) -> Dict[str, Any]:
        """Get recent financial data of specific type"""
        query = BudgetMemoryQuery(
            query_text=data_type, memory_types=[data_type], max_results=3
        )
        recent_items = self.retrieve(query)

        if not recent_items:
            return {}

        latest_item = recent_items[0]
        return latest_item.financial_data if latest_item.financial_data else {}

    def save_to_file(self, filename: str):
        """Save budget memory to file"""
        data = {
            "short_term": [item.model_dump() for item in self.short_term_memory],
            "long_term": {k: v.model_dump() for k, v in self.long_term_memory.items()},
            "stats": self.stats,
        }

        with open(filename, "w") as f:
            json.dump(data, f, default=str, indent=2)

    def load_from_file(self, filename: str):
        """Load budget memory from file"""
        try:
            with open(filename, "r") as f:
                data = json.load(f)

            # Reconstruct memory items
            self.short_term_memory = [
                BudgetMemoryItem(**item_data)
                for item_data in data.get("short_term", [])
            ]

            self.long_term_memory = {
                k: BudgetMemoryItem(**item_data)
                for k, item_data in data.get("long_term", {}).items()
            }

            self.stats = data.get("stats", self.stats)

        except FileNotFoundError:
            print("Budget memory file {filename} not found, starting with empty memory")


# Example usage and testing
if __name__ == "__main__":
    memory = BudgetMemoryLayer()

    # Store some budget memories
    print("=== Budget Memory Layer Testing ===")

    # Store income data
    income_id = memory.store_income_data({"salary": 45000, "freelance": 5000}, 50000)
    print(f"Stored income data with ID: {income_id}")

    # Store expense data
    expense_id = memory.store_expense_data(
        {"Housing": [{"name": "rent", "amount": 15000}]},
        {"Housing": 15000, "Food": 8000, "Transport": 3000},
    )
    print(f"Stored expense data with ID: {expense_id}")

    # Store analysis result
    analysis_id = memory.store_analysis_result(
        "savings_calculation", {"savings_amount": 20100, "savings_rate": 40.2}
    )
    print(f"Stored analysis with ID: {analysis_id}")

    # Test retrieval
    query = BudgetMemoryQuery("income", memory_types=["income"], min_importance=0.5)
    results = memory.retrieve(query)

    print(f"\nRetrieved {len(results)} income memories:")
    for result in results:
        print(
            f"- {result.content} (Type: {result.memory_type}, Importance: {result.importance})"
        )

    # Test working memory
    memory.update_working_memory(results)

    # Get budget summary
    summary = memory.get_budget_summary()
    print(f"\nBudget Memory Summary:")
    print(f"Short-term: {summary['short_term_count']}")
    print(f"Long-term: {summary['long_term_count']}")
    print(f"Working: {summary['working_memory_count']}")
    print(f"Memory types: {summary['memory_types']}")
    print(f"Recent income: {summary['recent_income']}")
