from sqlalchemy import Column, String, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

from ..db.database import Base


class TransactionDB(Base):
    """Database model for transactions - linked to users"""
    __tablename__ = "transactions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))

    # Foreign keys
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    account_id = Column(String, ForeignKey("user_accounts.id"), nullable=True, index=True)

    # Transaction details
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    merchant = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    type = Column(String(20), nullable=False, default="expense")  # expense or income
    description = Column(String(500), nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="transactions")
    account = relationship("UserAccount", back_populates="transactions")

    def __repr__(self):
        return f"<TransactionDB(id='{self.id}', merchant='{self.merchant}', amount={self.amount})>"

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "merchant": self.merchant,
            "category": self.category,
            "amount": self.amount,
            "type": self.type,
            "description": self.description,
            "user_id": self.user_id,
            "account_id": self.account_id
        }
