"""
Authentication Routes for AI Personal Finance Agent
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..db.database import get_db
from ..api.deps import get_current_user, get_current_active_user
from ..services.auth_service import AuthService
from ..schemas.user import (
    UserCreate, UserLogin, UserUpdate, PasswordChange,
    UserAccountCreate, UserResponse, AuthResponse,
    UserAccountResponse, UserAccountList, Token
)
from ..models.user import User

router = APIRouter(tags=["Authentication"])


# ============ Registration & Login ============

@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user account.

    Creates a new user with default main account.
    Returns user details and authentication tokens.
    """
    auth_service = AuthService(db)
    user, tokens = auth_service.register_user(user_data)

    return AuthResponse(
        user=UserResponse.from_orm(user),
        tokens=Token(**tokens)
    )


@router.post("/login", response_model=AuthResponse)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    Login with username/email and password.

    Returns user details and authentication tokens.
    """
    auth_service = AuthService(db)
    user, tokens = auth_service.authenticate_user(login_data)

    return AuthResponse(
        user=UserResponse.from_orm(user),
        tokens=Token(**tokens)
    )


@router.post("/refresh", response_model=Token)
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    """
    Refresh access token using refresh token.
    """
    auth_service = AuthService(db)
    tokens = auth_service.refresh_access_token(refresh_token)
    return Token(**tokens)


# ============ User Profile ============

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_active_user)):
    """
    Get current user's profile information.
    """
    return UserResponse.from_orm(current_user)


@router.put("/me", response_model=UserResponse)
def update_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update current user's profile.
    """
    auth_service = AuthService(db)
    updated_user = auth_service.update_profile(current_user, update_data)
    return UserResponse.from_orm(updated_user)


@router.post("/me/change-password")
def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Change current user's password.
    """
    auth_service = AuthService(db)
    auth_service.change_password(current_user, password_data)

    return {
        "success": True,
        "message": "Password changed successfully"
    }


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete current user's account and all associated data.
    """
    auth_service = AuthService(db)
    auth_service.delete_user(current_user)

    return {"success": True, "message": "Account deleted successfully"}


# ============ User Accounts (Multi-account support) ============

@router.get("/accounts", response_model=UserAccountList)
def get_accounts(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all financial accounts for the current user.
    """
    auth_service = AuthService(db)
    accounts = auth_service.get_user_accounts(current_user)

    return UserAccountList(
        accounts=[UserAccountResponse.from_orm(acc) for acc in accounts],
        count=len(accounts)
    )


@router.post("/accounts", response_model=UserAccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(
    account_data: UserAccountCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new financial account (e.g., savings, credit card).
    """
    auth_service = AuthService(db)
    new_account = auth_service.create_account(current_user, account_data)

    return UserAccountResponse.from_orm(new_account)


@router.get("/accounts/{account_id}", response_model=UserAccountResponse)
def get_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific account.
    """
    auth_service = AuthService(db)
    account = auth_service.get_account_by_id(current_user, account_id)

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    return UserAccountResponse.from_orm(account)


@router.delete("/accounts/{account_id}")
def deactivate_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deactivate a financial account (soft delete).
    """
    auth_service = AuthService(db)
    auth_service.deactivate_account(current_user, account_id)

    return {
        "success": True,
        "message": "Account deactivated successfully"
    }


# ============ Health Check ============

@router.get("/health")
def auth_health_check():
    """Health check for authentication service"""
    return {"status": "healthy", "service": "authentication"}
