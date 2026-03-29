from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class Transaction(BaseModel):
    id: str
    date: datetime
    amount: float
    merchant: str
    category: str
    type: str = "expense"  # expense or income
    description: Optional[str] = None


class TransactionAnalysis(BaseModel):
    total_spent: float
    total_income: float
    net_flow: float
    category_breakdown: dict
    month_over_month_change: float
    top_merchants: list
    unusual_transactions: list


class SpendingInsight(BaseModel):
    category: str
    current_period_amount: float
    previous_period_amount: float
    percentage_change: float
    trend: str
    insight_text: str


class AnomalyAlert(BaseModel):
    transaction_id: str
    severity: str
    reason: str
    suggested_action: str


class BudgetSuggestion(BaseModel):
    category: str
    current_spending: float
    suggested_budget: float
    reasoning: str
    potential_savings: float


class NLQueryResponse(BaseModel):
    query: str
    answer: str
    relevant_transactions: list
    insights_generated: list
