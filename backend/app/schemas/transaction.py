from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TransactionCreate(BaseModel):
    """Schema for creating a new transaction"""
    date: str  # ISO format: YYYY-MM-DD or YYYY-MM-DD HH:MM
    merchant: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    type: str = Field(default="expense")  # expense or income
    description: Optional[str] = Field(None, max_length=500)
    account_id: Optional[str] = None


class TransactionUpdate(BaseModel):
    """Schema for updating a transaction"""
    date: Optional[str] = None
    merchant: Optional[str] = Field(None, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[str] = None
    description: Optional[str] = Field(None, max_length=500)


class TransactionResponse(BaseModel):
    """Schema for transaction response"""
    id: str
    date: datetime
    merchant: str
    category: str
    amount: float
    type: str
    description: Optional[str] = None
    user_id: str
    account_id: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TransactionList(BaseModel):
    """Schema for list of transactions"""
    transactions: list[TransactionResponse]
    total_count: int


class QueryRequest(BaseModel):
    """Schema for natural language query"""
    query: str = Field(..., min_length=1, max_length=1000)
    language: Optional[str] = Field(default="en")  # en, hi, etc.


class ChatMessage(BaseModel):
    """Schema for chat message"""
    message: str = Field(..., min_length=1, max_length=1000)


class DashboardSummary(BaseModel):
    """Schema for dashboard summary"""
    total_spent_this_month: float
    total_income_this_month: float
    net_flow: float
    transaction_count: int


class DashboardResponse(BaseModel):
    """Schema for dashboard data"""
    summary: DashboardSummary
    spending_analysis: dict
    security: dict
    budget: dict
    recent_transactions: list
