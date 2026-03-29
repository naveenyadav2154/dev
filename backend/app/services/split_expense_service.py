"""
Split Expense Service - Handles logic for splitting expenses and calculating balances
"""
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime

from ..models.split_expense import (
    ExpenseGroup, GroupMember, SplitExpense, SplitParticipant,
    Settlement, SplitType, SettlementStatus
)
from ..models.user import User
from ..schemas.split_expense import (
    SplitExpenseCreate, ExpenseGroupCreate, GroupMemberCreate,
    SettlementCreate, QuickSplitCreate
)


class SplitExpenseService:
    """Service for managing split expenses"""

    def __init__(self, db: Session):
        self.db = db

    # ============ Group Management ============

    def create_group(self, user_id: str, group_data: ExpenseGroupCreate) -> ExpenseGroup:
        """Create a new expense group with user's preferred currency"""
        # Get user's preferred currency
        user = self.db.query(User).filter(User.id == user_id).first()
        user_currency = user.currency if user else 'INR'

        # Create group
        group = ExpenseGroup(
            name=group_data.name,
            description=group_data.description,
            created_by=user_id,
            currency=group_data.currency or user_currency
        )
        self.db.add(group)
        self.db.flush()  # Get the group ID

        # Add creator as first member
        creator_member = GroupMember(
            group_id=group.id,
            user_id=user_id,
            name="You",  # Will be replaced with actual user name
            is_registered_user=True
        )
        self.db.add(creator_member)

        # Add other members
        for member_data in group_data.members:
            member = GroupMember(
                group_id=group.id,
                user_id=member_data.user_id,
                name=member_data.name,
                email=member_data.email,
                is_registered_user=member_data.is_registered_user
            )
            self.db.add(member)

        self.db.commit()
        self.db.refresh(group)
        return group

    def get_user_groups(self, user_id: str) -> List[ExpenseGroup]:
        """Get all groups where user is a member"""
        # Get groups where user is a member
        from sqlalchemy import select
        member_groups = select(GroupMember.group_id).where(
            GroupMember.user_id == user_id
        ).scalar_subquery()

        return self.db.query(ExpenseGroup).filter(
            ExpenseGroup.id.in_(member_groups),
            ExpenseGroup.is_active == True
        ).all()

    def get_group(self, group_id: str, user_id: str) -> Optional[ExpenseGroup]:
        """Get group details if user is a member"""
        # Check if user is member
        is_member = self.db.query(GroupMember).filter(
            GroupMember.group_id == group_id,
            GroupMember.user_id == user_id
        ).first()

        if not is_member:
            return None

        return self.db.query(ExpenseGroup).filter(
            ExpenseGroup.id == group_id
        ).first()

    def add_group_member(self, group_id: str, member_data: GroupMemberCreate) -> GroupMember:
        """Add a member to a group"""
        member = GroupMember(
            group_id=group_id,
            user_id=member_data.user_id,
            name=member_data.name,
            email=member_data.email,
            is_registered_user=member_data.is_registered_user
        )
        self.db.add(member)
        self.db.commit()
        self.db.refresh(member)
        return member

    # ============ Split Expense Creation ============

    def create_split_expense(self, user_id: str, expense_data: SplitExpenseCreate) -> SplitExpense:
        """Create a new split expense with calculated shares"""
        # Parse date
        if expense_data.expense_date:
            expense_date = datetime.fromisoformat(expense_data.expense_date)
        else:
            expense_date = datetime.now()

        # Create the expense
        expense = SplitExpense(
            description=expense_data.description,
            total_amount=expense_data.total_amount,
            currency=expense_data.currency,
            paid_by=expense_data.paid_by,
            group_id=expense_data.group_id,
            split_type=expense_data.split_type,
            category=expense_data.category,
            expense_date=expense_date,
            created_by=user_id
        )
        self.db.add(expense)
        self.db.flush()

        # Calculate shares based on split type
        participants = expense_data.participants
        total = expense_data.total_amount

        if expense_data.split_type == SplitType.EQUAL:
            share_per_person = total / len(participants)
            for p in participants:
                participant = SplitParticipant(
                    expense_id=expense.id,
                    member_id=p.member_id,
                    share_amount=share_per_person,
                    share_value=None,
                    amount_paid=total if p.member_id == expense_data.paid_by else 0.0
                )
                self.db.add(participant)

        elif expense_data.split_type == SplitType.PERCENTAGE:
            for p in participants:
                share_amount = (p.share_value / 100) * total
                participant = SplitParticipant(
                    expense_id=expense.id,
                    member_id=p.member_id,
                    share_amount=share_amount,
                    share_value=p.share_value,
                    amount_paid=total if p.member_id == expense_data.paid_by else 0.0
                )
                self.db.add(participant)

        elif expense_data.split_type == SplitType.EXACT:
            for p in participants:
                participant = SplitParticipant(
                    expense_id=expense.id,
                    member_id=p.member_id,
                    share_amount=p.share_value or 0,
                    share_value=p.share_value,
                    amount_paid=total if p.member_id == expense_data.paid_by else 0.0
                )
                self.db.add(participant)

        elif expense_data.split_type == SplitType.SHARES:
            total_shares = sum(p.share_value or 1 for p in participants)
            for p in participants:
                share_amount = (p.share_value / total_shares) * total
                participant = SplitParticipant(
                    expense_id=expense.id,
                    member_id=p.member_id,
                    share_amount=share_amount,
                    share_value=p.share_value,
                    amount_paid=total if p.member_id == expense_data.paid_by else 0.0
                )
                self.db.add(participant)

        self.db.commit()
        self.db.refresh(expense)
        return expense

    def create_quick_split(self, user_id: str, split_data: QuickSplitCreate) -> SplitExpense:
        """Create a quick split without a formal group"""
        # Create a temporary group
        group_data = ExpenseGroupCreate(
            name=f"Quick Split: {split_data.description[:30]}",
            description="Temporary group for quick split",
            currency="USD",
            members=[]
        )

        group = self.create_group(user_id, group_data)

        # Get the creator's member ID
        creator_member = self.db.query(GroupMember).filter(
            GroupMember.group_id == group.id,
            GroupMember.user_id == user_id
        ).first()

        # Add other members
        member_ids = [creator_member.id]
        for name in split_data.split_with:
            member = self.add_group_member(group.id, GroupMemberCreate(name=name))
            member_ids.append(member.id)

        # Determine payer
        paid_by = creator_member.id if split_data.paid_by_you else member_ids[1]

        # Create expense
        expense_data = SplitExpenseCreate(
            description=split_data.description,
            total_amount=split_data.total_amount,
            paid_by=paid_by,
            group_id=group.id,
            split_type=split_data.split_type,
            category=split_data.category,
            expense_date=split_data.expense_date,
            participants=[{"member_id": m} for m in member_ids]
        )

        return self.create_split_expense(user_id, expense_data)

    # ============ Get Expenses ============

    def get_group_expenses(self, group_id: str) -> List[SplitExpense]:
        """Get all expenses in a group"""
        return self.db.query(SplitExpense).filter(
            SplitExpense.group_id == group_id
        ).order_by(SplitExpense.expense_date.desc()).all()

    def get_user_expenses(self, user_id: str) -> List[SplitExpense]:
        """Get all expenses where user is involved"""
        # Get user's member IDs across all groups
        user_members = self.db.query(GroupMember.id).filter(
            GroupMember.user_id == user_id
        ).subquery()

        # Get expenses where user is a participant
        return self.db.query(SplitExpense).join(
            SplitParticipant
        ).filter(
            SplitParticipant.member_id.in_(user_members)
        ).order_by(SplitExpense.expense_date.desc()).all()

    # ============ Balance Calculations ============

    def calculate_group_balances(self, group_id: str) -> Dict:
        """Calculate all balances in a group"""
        members = self.db.query(GroupMember).filter(
            GroupMember.group_id == group_id
        ).all()

        expenses = self.db.query(SplitExpense).filter(
            SplitExpense.group_id == group_id
        ).all()

        # Initialize balances
        balances = {}
        for member in members:
            balances[member.id] = {
                "member_id": member.id,
                "member_name": member.name,
                "total_paid": 0.0,
                "total_owed": 0.0,
                "balance": 0.0
            }

        # Calculate from expenses
        total_expenses = 0.0
        for expense in expenses:
            total_expenses += expense.total_amount

            for participant in expense.participants:
                member_id = participant.member_id
                if member_id in balances:
                    balances[member_id]["total_owed"] += participant.share_amount
                    balances[member_id]["total_paid"] += participant.amount_paid

        # Apply settlements to balances
        settlements = self.db.query(Settlement).filter(
            Settlement.group_id == group_id
        ).all()

        for settlement in settlements:
            # From member (payer) - they are paying what they owe
            # This increases their total_paid, which increases their balance toward 0
            if settlement.from_member_id in balances:
                balances[settlement.from_member_id]["total_paid"] += settlement.amount

            # To member (receiver) - they are being paid back
            # They effectively "owe" more now (in the accounting sense) to balance the books
            # Example: If Alice paid $100 and was owed $50, balance = $50
            # After receiving $50, her balance should be $0, so total_owed becomes $100
            if settlement.to_member_id in balances:
                balances[settlement.to_member_id]["total_owed"] += settlement.amount

        # Calculate net balance after settlements
        for member_id in balances:
            balances[member_id]["balance"] = (
                balances[member_id]["total_paid"] - balances[member_id]["total_owed"]
            )

        # Generate suggested settlements
        suggested = self._suggest_settlements(balances)

        return {
            "members": list(balances.values()),
            "total_expenses": total_expenses,
            "suggested_settlements": suggested
        }

    def _suggest_settlements(self, balances: Dict) -> List[Dict]:
        """Generate suggested settlements to minimize transactions"""
        # Separate creditors (positive balance) and debtors (negative balance)
        creditors = []
        debtors = []

        for member_id, data in balances.items():
            if data["balance"] > 0.01:  # Is owed money
                creditors.append({
                    "member_id": member_id,
                    "member_name": data["member_name"],
                    "amount": data["balance"]
                })
            elif data["balance"] < -0.01:  # Owes money
                debtors.append({
                    "member_id": member_id,
                    "member_name": data["member_name"],
                    "amount": -data["balance"]
                })

        # Sort by amount
        creditors.sort(key=lambda x: x["amount"], reverse=True)
        debtors.sort(key=lambda x: x["amount"], reverse=True)

        settlements = []
        i, j = 0, 0

        while i < len(debtors) and j < len(creditors):
            debtor = debtors[i]
            creditor = creditors[j]

            amount = min(debtor["amount"], creditor["amount"])

            settlements.append({
                "from_member_id": debtor["member_id"],
                "from_member_name": debtor["member_name"],
                "to_member_id": creditor["member_id"],
                "to_member_name": creditor["member_name"],
                "amount": round(amount, 2)
            })

            debtor["amount"] -= amount
            creditor["amount"] -= amount

            if debtor["amount"] < 0.01:
                i += 1
            if creditor["amount"] < 0.01:
                j += 1

        return settlements

    # ============ Settlements ============

    def record_settlement(self, user_id: str, group_id: str, settlement_data: SettlementCreate) -> Settlement:
        """Record a settlement between members"""
        settlement = Settlement(
            group_id=group_id,
            from_member_id=settlement_data.from_member_id,
            to_member_id=settlement_data.to_member_id,
            amount=settlement_data.amount,
            expense_id=settlement_data.expense_id,
            notes=settlement_data.notes
        )
        self.db.add(settlement)

        # Update participant settlement status if applicable
        if settlement_data.expense_id:
            participant = self.db.query(SplitParticipant).filter(
                SplitParticipant.expense_id == settlement_data.expense_id,
                SplitParticipant.member_id == settlement_data.from_member_id
            ).first()

            if participant:
                participant.amount_paid += settlement_data.amount
                if participant.amount_paid >= participant.share_amount:
                    participant.settlement_status = SettlementStatus.SETTLED
                    participant.settled_at = datetime.now()
                else:
                    participant.settlement_status = SettlementStatus.PARTIAL

        self.db.commit()
        self.db.refresh(settlement)
        return settlement

    def get_settlement_history(self, group_id: str) -> List[Settlement]:
        """Get all settlements in a group"""
        return self.db.query(Settlement).filter(
            Settlement.group_id == group_id
        ).order_by(Settlement.settled_at.desc()).all()

    def get_group_activity_feed(self, group_id: str) -> List[Dict]:
        """Get combined activity feed for a group (expenses and settlements)"""
        from datetime import timezone
        activities = []

        # Get expenses
        expenses = self.db.query(SplitExpense).filter(
            SplitExpense.group_id == group_id
        ).all()

        for expense in expenses:
            payer_name = expense.payer.name if expense.payer else "Unknown"
            # Convert to UTC ISO format with Z suffix
            timestamp = None
            if expense.created_at:
                ts = expense.created_at
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=timezone.utc)
                timestamp = ts.isoformat().replace('+00:00', 'Z')

            activities.append({
                "type": "expense",
                "id": expense.id,
                "description": expense.description,
                "amount": expense.total_amount,
                "actor": payer_name,
                "timestamp": timestamp,
                "details": f"added expense '{expense.description}' for {expense.total_amount:.2f}"
            })

        # Get settlements
        settlements = self.db.query(Settlement).filter(
            Settlement.group_id == group_id
        ).all()

        for settlement in settlements:
            from_name = settlement.from_member.name if settlement.from_member else "Unknown"
            to_name = settlement.to_member.name if settlement.to_member else "Unknown"
            # Convert to UTC ISO format with Z suffix
            timestamp = None
            if settlement.settled_at:
                ts = settlement.settled_at
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=timezone.utc)
                timestamp = ts.isoformat().replace('+00:00', 'Z')

            activities.append({
                "type": "settlement",
                "id": settlement.id,
                "amount": settlement.amount,
                "actor": from_name,
                "recipient": to_name,
                "timestamp": timestamp,
                "details": f"settled {settlement.amount:.2f} to {to_name}",
                "notes": settlement.notes
            })

        # Sort by timestamp descending (most recent first)
        activities.sort(key=lambda x: x["timestamp"] if x["timestamp"] else "", reverse=True)

        return activities

    # ============ Member Management ============

    def remove_group_member(self, group_id: str, member_id: str, user_id: str) -> bool:
        """Remove a member from group if they have zero balance"""
        # Check if user is creator
        group = self.db.query(ExpenseGroup).filter(
            ExpenseGroup.id == group_id
        ).first()

        if not group:
            raise ValueError("Group not found")

        if group.created_by != user_id:
            raise PermissionError("Only the group creator can remove members")

        # Get member to remove
        member = self.db.query(GroupMember).filter(
            GroupMember.id == member_id,
            GroupMember.group_id == group_id
        ).first()

        if not member:
            raise ValueError("Member not found in this group")

        # Don't allow removing yourself (creator)
        if member.user_id == user_id:
            raise ValueError("Cannot remove yourself from the group")

        # Calculate member's balance (includes settlements)
        balances = self.calculate_group_balances(group_id)
        member_balance = None
        for b in balances["members"]:
            if b["member_id"] == member_id:
                member_balance = b["balance"]
                break

        if member_balance is None:
            raise ValueError("Could not calculate member balance")

        # Check if member has any balance (owed or owing)
        if abs(member_balance) > 0.01:
            raise ValueError(f"Cannot remove member with unsettled balance of ${abs(member_balance):.2f}")

        # Remove member
        self.db.delete(member)
        self.db.commit()
        return True

    def get_member_balance(self, group_id: str, member_id: str) -> Dict:
        """Get balance for a specific member in a group"""
        balances = self.calculate_group_balances(group_id)
        for b in balances["members"]:
            if b["member_id"] == member_id:
                return b
        return None

    # ============ Group Deletion ============

    def can_delete_group(self, group_id: str) -> bool:
        """Check if all balances in a group are settled"""
        balances = self.calculate_group_balances(group_id)

        # Check if any member has a non-zero balance
        for member_balance in balances["members"]:
            if abs(member_balance["balance"]) > 0.01:
                return False
        return True

    def delete_group(self, group_id: str, user_id: str) -> bool:
        """Delete a group if user is creator and all balances are settled"""
        group = self.db.query(ExpenseGroup).filter(
            ExpenseGroup.id == group_id
        ).first()

        if not group:
            return False

        # Only creator can delete
        if group.created_by != user_id:
            raise PermissionError("Only the group creator can delete the group")

        # Check if all balances are settled
        if not self.can_delete_group(group_id):
            raise ValueError("Cannot delete group with unsettled balances")

        # Soft delete - mark as inactive
        group.is_active = False
        self.db.commit()
        return True

    # ============ Person-wise Summary ============

    def get_person_wise_summary(self, user_id: str) -> Dict:
        """Get summary of amounts owed to/from each person (after settlements)"""
        # Get all groups where user is a member
        user_groups = self.get_user_groups(user_id)

        person_balances = {}  # name -> { owed_to_you: float, you_owe: float }

        for group in user_groups:
            # Get current user's member record in this group
            user_member = self.db.query(GroupMember).filter(
                GroupMember.group_id == group.id,
                GroupMember.user_id == user_id
            ).first()

            if not user_member:
                continue

            # Calculate balances for this group (includes settlements)
            balances = self.calculate_group_balances(group.id)

            # Find the current user's balance
            user_balance_data = None
            for m in balances["members"]:
                if m["member_id"] == user_member.id:
                    user_balance_data = m
                    break

            if not user_balance_data:
                continue

            user_balance = user_balance_data["balance"]  # positive = owed, negative = owes

            for member_data in balances["members"]:
                member_id = member_data["member_id"]
                member_name = member_data["member_name"]
                member_balance = member_data["balance"]

                # Skip the current user
                if member_id == user_member.id:
                    continue

                if member_name not in person_balances:
                    person_balances[member_name] = {
                        "person_name": member_name,
                        "owed_to_you": 0.0,
                        "you_owe": 0.0,
                        "net_balance": 0.0,
                        "groups": []
                    }

                # Calculate the actual debt between these two people
                # This is a simplified calculation - the actual debt depends on
                # the specific expense splits and settlements

                # If user is owed money overall and this member owes money
                if user_balance > 0.01 and member_balance < -0.01:
                    # The member's debt to the group contributes to what they might owe user
                    # We estimate this proportionally
                    total_debt_in_group = sum(abs(m["balance"]) for m in balances["members"] if m["balance"] < 0)
                    if total_debt_in_group > 0:
                        # Proportion of user's credit that comes from this member's debt
                        proportion = abs(member_balance) / total_debt_in_group
                        person_balances[member_name]["owed_to_you"] += user_balance * proportion

                # If user owes money overall and this member is owed money
                elif user_balance < -0.01 and member_balance > 0.01:
                    # User's debt to the group - estimate what they owe this member
                    total_credit_in_group = sum(m["balance"] for m in balances["members"] if m["balance"] > 0)
                    if total_credit_in_group > 0:
                        proportion = member_balance / total_credit_in_group
                        person_balances[member_name]["you_owe"] += abs(user_balance) * proportion

                # Track which groups this person is in with you
                if group.name not in person_balances[member_name]["groups"]:
                    person_balances[member_name]["groups"].append(group.name)

        # Calculate net balance for each person
        for name, data in person_balances.items():
            data["net_balance"] = data["owed_to_you"] - data["you_owe"]

        # Sort by net balance (highest owed to you first)
        sorted_balances = sorted(
            person_balances.values(),
            key=lambda x: x["net_balance"],
            reverse=True
        )

        return {
            "people": sorted_balances,
            "total_owed_to_you": sum(p["owed_to_you"] for p in person_balances.values()),
            "total_you_owe": sum(p["you_owe"] for p in person_balances.values()),
            "net_balance": sum(p["net_balance"] for p in person_balances.values())
        }
