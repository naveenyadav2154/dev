"""
Split Expense Routes - API endpoints for managing shared expenses
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..db.database import get_db
from ..api.deps import get_current_active_user
from ..services.split_expense_service import SplitExpenseService
from ..schemas.split_expense import (
    ExpenseGroupCreate, ExpenseGroupResponse, GroupMemberCreate,
    SplitExpenseCreate, SplitExpenseResponse, SettlementCreate,
    QuickSplitCreate, GroupSummary, SettlementResponse
)
from ..models.user import User
from ..models.split_expense import GroupMember

router = APIRouter(prefix="/splits", tags=["Split Expenses"])


# ============ Group Management ============

@router.post("/groups", response_model=ExpenseGroupResponse, status_code=status.HTTP_201_CREATED)
def create_group(
    group_data: ExpenseGroupCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new expense group"""
    service = SplitExpenseService(db)
    group = service.create_group(current_user.id, group_data)
    return group.to_dict()


@router.get("/groups", response_model=List[ExpenseGroupResponse])
def get_my_groups(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all groups where current user is a member"""
    service = SplitExpenseService(db)
    groups = service.get_user_groups(current_user.id)
    return [g.to_dict() for g in groups]


@router.get("/groups/{group_id}", response_model=ExpenseGroupResponse)
def get_group(
    group_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get group details"""
    service = SplitExpenseService(db)
    group = service.get_group(group_id, current_user.id)

    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    return group.to_dict()


@router.post("/groups/{group_id}/members", status_code=status.HTTP_201_CREATED)
def add_member(
    group_id: str,
    member_data: GroupMemberCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a member to a group"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    member = service.add_group_member(group_id, member_data)
    return {"success": True, "member": {"id": member.id, "name": member.name}}


@router.get("/groups/{group_id}/balances")
def get_group_balances(
    group_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get balance summary for a group"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    balances = service.calculate_group_balances(group_id)
    return balances


@router.post("/groups/{group_id}/expenses", response_model=SplitExpenseResponse, status_code=status.HTTP_201_CREATED)
def add_expense_to_group(
    group_id: str,
    expense_data: SplitExpenseCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a new expense to an existing group"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    # Ensure expense is associated with this group
    expense_data.group_id = group_id

    expense = service.create_split_expense(current_user.id, expense_data)
    return expense.to_dict()


@router.get("/groups/{group_id}/can-delete")
def check_can_delete_group(
    group_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Check if a group can be deleted (all balances settled)"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    can_delete = service.can_delete_group(group_id)
    return {
        "can_delete": can_delete,
        "is_creator": group.created_by == current_user.id
    }


@router.delete("/groups/{group_id}")
def delete_group(
    group_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a group if creator and all balances are settled"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    try:
        service.delete_group(group_id, current_user.id)
        return {"success": True, "message": "Group deleted successfully"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============ Split Expenses ============

@router.post("/expenses", response_model=SplitExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_split_expense(
    expense_data: SplitExpenseCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new split expense"""
    service = SplitExpenseService(db)
    expense = service.create_split_expense(current_user.id, expense_data)
    return expense.to_dict()


@router.post("/expenses/quick", response_model=SplitExpenseResponse)
def quick_split(
    split_data: QuickSplitCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Quickly create a split without setting up a group first"""
    service = SplitExpenseService(db)
    expense = service.create_quick_split(current_user.id, split_data)
    return expense.to_dict()


@router.get("/groups/{group_id}/expenses", response_model=List[SplitExpenseResponse])
def get_group_expenses(
    group_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all expenses in a group"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    expenses = service.get_group_expenses(group_id)
    return [e.to_dict() for e in expenses]


@router.get("/my-expenses", response_model=List[SplitExpenseResponse])
def get_my_expenses(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all expenses where current user is involved"""
    service = SplitExpenseService(db)
    expenses = service.get_user_expenses(current_user.id)
    return [e.to_dict() for e in expenses]


# ============ Settlements ============

@router.post("/groups/{group_id}/settlements", response_model=SettlementResponse)
def record_settlement(
    group_id: str,
    settlement_data: SettlementCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Record a settlement payment"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    settlement = service.record_settlement(current_user.id, group_id, settlement_data)
    return SettlementResponse.from_orm(settlement)


@router.get("/groups/{group_id}/settlements", response_model=List[SettlementResponse])
def get_settlements(
    group_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get settlement history for a group"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    settlements = service.get_settlement_history(group_id)
    return [s.to_dict() for s in settlements]


@router.get("/groups/{group_id}/activity")
def get_group_activity(
    group_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get activity feed for a group (expenses and settlements)"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    activities = service.get_group_activity_feed(group_id)
    return {"activities": activities}


@router.delete("/groups/{group_id}/members/{member_id}")
def remove_member(
    group_id: str,
    member_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Remove a member from group if they have zero balance"""
    service = SplitExpenseService(db)

    # Verify user is in the group
    group = service.get_group(group_id, current_user.id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    try:
        service.remove_group_member(group_id, member_id, current_user.id)
        return {"success": True, "message": "Member removed successfully"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============ Summary ============

@router.get("/summary")
def get_splits_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get overall summary of user's split expenses"""
    service = SplitExpenseService(db)

    # Get all user's groups
    groups = service.get_user_groups(current_user.id)

    summary = {
        "total_groups": len(groups),
        "total_owed": 0.0,
        "total_owing": 0.0,
        "groups": []
    }

    for group in groups:
        balances = service.calculate_group_balances(group.id)

        # Find current user's balance in this group
        user_member = db.query(GroupMember).filter(
            GroupMember.group_id == group.id,
            GroupMember.user_id == current_user.id
        ).first()

        if user_member:
            for member_balance in balances["members"]:
                if member_balance["member_id"] == user_member.id:
                    balance = member_balance["balance"]
                    if balance > 0:
                        summary["total_owed"] += balance
                    else:
                        summary["total_owing"] += abs(balance)

                    summary["groups"].append({
                        "group_id": group.id,
                        "group_name": group.name,
                        "balance": balance,
                        "you_are_owed": member_balance["total_paid"] - member_balance["total_owed"] if balance > 0 else 0,
                        "you_owe": abs(balance) if balance < 0 else 0
                    })

    summary["net_balance"] = summary["total_owed"] - summary["total_owing"]
    return summary


@router.get("/people-summary")
def get_people_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get summary of amounts owed to/from each person across all groups"""
    service = SplitExpenseService(db)
    return service.get_person_wise_summary(current_user.id)
