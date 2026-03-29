from pydantic import BaseModel, Field, validator, root_validator
from typing import Optional, List
from datetime import datetime


# ============== Group Schemas ==============

class GroupMemberCreate(BaseModel):
    """Add a member to a group"""
    name: str = Field(..., min_length=1, max_length=100)
    email: Optional[str] = Field(None, max_length=255)
    user_id: Optional[str] = None  # For registered users
    is_registered_user: bool = False


class GroupMemberResponse(BaseModel):
    """Group member response"""
    id: str
    group_id: str
    user_id: Optional[str] = None
    name: str
    email: Optional[str] = None
    is_registered_user: bool = False
    joined_at: datetime

    class Config:
        orm_mode = True


class ExpenseGroupCreate(BaseModel):
    """Create a new expense group"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    currency: str = Field(default="USD", max_length=10)
    members: List[GroupMemberCreate] = []


class ExpenseGroupResponse(BaseModel):
    """Expense group response"""
    id: str
    name: str
    description: Optional[str] = None
    created_by: str
    currency: str
    is_active: bool
    created_at: datetime
    members: Optional[List[GroupMemberResponse]] = None

    class Config:
        orm_mode = True


# ============== Split Participant Schemas ==============

class SplitParticipantCreate(BaseModel):
    """Create a split participant"""
    member_id: str
    share_value: Optional[float] = None  # For percentage/exact/shares


class SplitParticipantResponse(BaseModel):
    """Split participant response"""
    id: str
    expense_id: str
    member_id: str
    member_name: Optional[str]
    share_amount: float
    share_value: Optional[float]
    amount_paid: float
    settlement_status: str
    balance: float

    class Config:
        orm_mode = True


# ============== Split Expense Schemas ==============

class SplitExpenseCreate(BaseModel):
    """Create a new split expense"""
    description: str = Field(..., min_length=1, max_length=255)
    total_amount: float = Field(..., gt=0)
    currency: str = Field(default="USD", max_length=10)
    paid_by: str  # member_id of who paid
    group_id: Optional[str] = None
    split_type: str = Field(default="equal")  # equal, percentage, exact, shares
    category: str = Field(default="other")
    expense_date: Optional[str] = None  # ISO format date
    participants: List[SplitParticipantCreate]

    @validator('split_type')
    def validate_split_type(cls, v):
        allowed = ['equal', 'percentage', 'exact', 'shares']
        if v not in allowed:
            raise ValueError(f'split_type must be one of {allowed}')
        return v


class SplitExpenseResponse(BaseModel):
    """Split expense response"""
    id: str
    description: str
    total_amount: float
    currency: str
    paid_by: str
    paid_by_name: Optional[str] = None
    group_id: Optional[str]
    group_name: Optional[str] = None
    split_type: str
    category: str
    expense_date: Optional[datetime]
    created_at: datetime
    participants: Optional[List[SplitParticipantResponse]] = None

    class Config:
        orm_mode = True


# ============== Balance and Settlement Schemas ==============

class BalanceSummary(BaseModel):
    """Balance summary for a member"""
    member_id: str
    member_name: str
    you_owe: float
    you_are_owed: float
    net_balance: float  # Positive = you're owed, Negative = you owe


class GroupBalance(BaseModel):
    """All balances in a group"""
    group_id: str
    group_name: str
    currency: str
    members: List[BalanceSummary]
    total_expenses: float
    pending_settlements: float


class SettlementCreate(BaseModel):
    """Create a settlement"""
    from_member_id: str  # Who is paying
    to_member_id: str  # Who is receiving payment
    amount: float = Field(..., gt=0)
    expense_id: Optional[str] = None
    notes: Optional[str] = None


class SettlementResponse(BaseModel):
    """Settlement response"""
    id: str
    group_id: Optional[str]
    from_member_id: str
    from_member_name: Optional[str]
    to_member_id: str
    to_member_name: Optional[str]
    amount: float
    currency: str
    expense_id: Optional[str]
    notes: Optional[str]
    settled_at: datetime

    class Config:
        orm_mode = True


# ============== Simplified Split Creation ==============

class QuickSplitCreate(BaseModel):
    """Quickly create a split without creating a group first"""
    description: str
    total_amount: float
    paid_by_you: bool = True
    split_with: List[str]  # List of names (email optional: "Name <email>")
    split_type: str = "equal"
    category: str = "other"
    expense_date: Optional[str] = None


class SuggestedSettlement(BaseModel):
    """Suggested settlement to minimize transactions"""
    from_member_id: str
    from_member_name: str
    to_member_id: str
    to_member_name: str
    amount: float


class GroupSummary(BaseModel):
    """Summary of a group with balances"""
    group: ExpenseGroupResponse
    balances: List[BalanceSummary]
    suggested_settlements: List[SuggestedSettlement]
    total_expenses: float
