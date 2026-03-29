from sqlalchemy import Column, String, DateTime, Float, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum

from ..db.database import Base


class SplitType(str, enum.Enum):
    EQUAL = "equal"          # Split equally among all participants
    PERCENTAGE = "percentage" # Split by percentage
    EXACT = "exact"          # Exact amounts for each person
    SHARES = "shares"        # Split by shares/units


class SettlementStatus(str, enum.Enum):
    PENDING = "pending"
    SETTLED = "settled"
    PARTIAL = "partial"


class ExpenseGroup(Base):
    """Group for shared expenses (e.g., Trip, Roommates, Family)"""
    __tablename__ = "expense_groups"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    currency = Column(String(10), default="USD")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    members = relationship("GroupMember", back_populates="group", cascade="all, delete-orphan")
    expenses = relationship("SplitExpense", back_populates="group")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_by": self.created_by,
            "currency": self.currency,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "member_count": len(self.members) if self.members else 0,
            "members": [m.to_dict() for m in self.members] if self.members else []
        }


class GroupMember(Base):
    """Members of an expense group"""
    __tablename__ = "group_members"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = Column(String, ForeignKey("expense_groups.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)  # Null for non-registered users
    name = Column(String(100), nullable=False)  # Display name in the group
    email = Column(String(255), nullable=True)
    is_registered_user = Column(Boolean, default=False)
    joined_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    group = relationship("ExpenseGroup", back_populates="members")
    user = relationship("User", foreign_keys=[user_id])

    def to_dict(self):
        return {
            "id": self.id,
            "group_id": self.group_id,
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "is_registered_user": self.is_registered_user,
            "joined_at": self.joined_at.isoformat() if self.joined_at else None
        }


class SplitExpense(Base):
    """Main expense that is split among participants"""
    __tablename__ = "split_expenses"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    description = Column(String(255), nullable=False)
    total_amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")

    # Who paid for this expense
    paid_by = Column(String, ForeignKey("group_members.id"), nullable=False)

    # Group context (optional - can be null for one-off splits)
    group_id = Column(String, ForeignKey("expense_groups.id"), nullable=True)

    # Split configuration
    split_type = Column(String, default=SplitType.EQUAL)
    category = Column(String(100), default="other")

    # Timestamps
    expense_date = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(String, ForeignKey("users.id"), nullable=False)

    # Relationships
    group = relationship("ExpenseGroup", back_populates="expenses")
    participants = relationship("SplitParticipant", back_populates="expense", cascade="all, delete-orphan")
    payer = relationship("GroupMember", foreign_keys=[paid_by])

    def to_dict(self):
        return {
            "id": self.id,
            "description": self.description,
            "total_amount": self.total_amount,
            "currency": self.currency,
            "paid_by": self.paid_by,
            "paid_by_name": self.payer.name if self.payer else None,
            "group_id": self.group_id,
            "split_type": self.split_type,
            "category": self.category,
            "expense_date": self.expense_date.isoformat() if self.expense_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "created_by": self.created_by
        }


class SplitParticipant(Base):
    """Individual participant in a split expense"""
    __tablename__ = "split_participants"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    expense_id = Column(String, ForeignKey("split_expenses.id"), nullable=False)
    member_id = Column(String, ForeignKey("group_members.id"), nullable=False)

    # How much this person owes (calculated based on split type)
    share_amount = Column(Float, nullable=False)

    # For percentage/exact/shares split types
    share_value = Column(Float, nullable=True)  # percentage value, exact amount, or share count

    # Settlement tracking
    amount_paid = Column(Float, default=0.0)
    settlement_status = Column(String, default=SettlementStatus.PENDING)
    settled_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    expense = relationship("SplitExpense", back_populates="participants")
    member = relationship("GroupMember")

    def to_dict(self):
        return {
            "id": self.id,
            "expense_id": self.expense_id,
            "member_id": self.member_id,
            "member_name": self.member.name if self.member else None,
            "share_amount": self.share_amount,
            "share_value": self.share_value,
            "amount_paid": self.amount_paid,
            "settlement_status": self.settlement_status,
            "settled_at": self.settled_at.isoformat() if self.settled_at else None,
            "balance": self.amount_paid - self.share_amount  # Positive = paid more, Negative = owes money
        }


class Settlement(Base):
    """Record of settlements between users"""
    __tablename__ = "settlements"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = Column(String, ForeignKey("expense_groups.id"), nullable=True)

    # Who paid whom
    from_member_id = Column(String, ForeignKey("group_members.id"), nullable=False)
    to_member_id = Column(String, ForeignKey("group_members.id"), nullable=False)

    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")

    # For which expense(s) - can be null if general settlement
    expense_id = Column(String, ForeignKey("split_expenses.id"), nullable=True)

    notes = Column(String(500), nullable=True)
    settled_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    from_member = relationship("GroupMember", foreign_keys=[from_member_id])
    to_member = relationship("GroupMember", foreign_keys=[to_member_id])

    def to_dict(self):
        return {
            "id": self.id,
            "group_id": self.group_id,
            "from_member_id": self.from_member_id,
            "from_member_name": self.from_member.name if self.from_member else None,
            "to_member_id": self.to_member_id,
            "to_member_name": self.to_member.name if self.to_member else None,
            "amount": self.amount,
            "currency": self.currency,
            "expense_id": self.expense_id,
            "notes": self.notes,
            "settled_at": self.settled_at.isoformat() if self.settled_at else None
        }
