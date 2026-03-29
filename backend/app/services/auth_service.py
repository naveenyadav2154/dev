from typing import Optional, Tuple
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from ..models.user import User, UserAccount
from ..schemas.user import (
    UserCreate, UserLogin, UserUpdate, PasswordChange,
    UserAccountCreate
)
from ..core.security import (
    get_password_hash, verify_password,
    create_access_token, create_refresh_token
)


class AuthService:
    """Service for handling authentication and user management"""

    def __init__(self, db: Session):
        self.db = db

    # ============ User Registration ============

    def register_user(self, user_data: UserCreate) -> Tuple[User, dict]:
        """Register a new user with account - supports email OR phone"""

        # Validate that at least one of email or phone is provided
        if not user_data.email and not user_data.phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either email or phone number is required"
            )

        # Check if email already exists (only if email is provided)
        if user_data.email and self.db.query(User).filter(User.email == user_data.email).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Check if phone already exists (only if phone is provided)
        if user_data.phone and self.db.query(User).filter(User.phone == user_data.phone).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Phone number already registered"
            )

        # Check if username already exists
        if self.db.query(User).filter(User.username == user_data.username).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )

        # Create user
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            email=user_data.email,
            phone=user_data.phone,
            username=user_data.username,
            hashed_password=hashed_password,
            full_name=user_data.full_name,
            currency=user_data.currency,
            timezone=user_data.timezone,
            is_active=True,
            is_verified=False
        )

        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)

        # Create default account for the user
        default_account = UserAccount(
            user_id=new_user.id,
            name="Main Account",
            type="checking",
            institution="Default",
            currency=new_user.currency,
            is_active=True
        )
        self.db.add(default_account)
        self.db.commit()

        # Generate tokens
        tokens = self._generate_tokens(new_user)

        return new_user, tokens

    # ============ User Login ============

    def authenticate_user(self, login_data: UserLogin) -> Tuple[User, dict]:
        """Authenticate user and return tokens - supports username, email, or phone"""
        # Find user by username, email, or phone
        user = self.db.query(User).filter(
            (User.username == login_data.username) |
            (User.email == login_data.username) |
            (User.phone == login_data.username)
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        # Verify password
        if not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )

        # Update last login
        user.last_login = datetime.now(timezone.utc)
        self.db.commit()

        # Generate tokens
        tokens = self._generate_tokens(user)

        return user, tokens

    # ============ Token Management ============

    def _generate_tokens(self, user: User) -> dict:
        """Generate access and refresh tokens for user"""
        token_data = {"sub": user.id, "username": user.username}

        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 86400  # 24 hours
        }

    def refresh_access_token(self, refresh_token: str) -> dict:
        """Get new access token using refresh token"""
        from ..core.security import decode_token

        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        user_id = payload.get("sub")
        user = self.db.query(User).filter(User.id == user_id).first()

        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )

        return self._generate_tokens(user)

    # ============ User Profile Management ============

    def update_profile(self, user: User, update_data: UserUpdate) -> User:
        """Update user profile"""
        if update_data.full_name is not None:
            user.full_name = update_data.full_name
        if update_data.phone is not None:
            user.phone = update_data.phone
        if update_data.currency is not None:
            user.currency = update_data.currency
        if update_data.timezone is not None:
            user.timezone = update_data.timezone

        self.db.commit()
        self.db.refresh(user)
        return user

    def change_password(self, user: User, password_data: PasswordChange) -> User:
        """Change user password"""
        # Verify current password
        if not verify_password(password_data.current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )

        # Update password
        user.hashed_password = get_password_hash(password_data.new_password)
        self.db.commit()
        return user

    def delete_user(self, user: User) -> None:
        """Delete user account"""
        self.db.delete(user)
        self.db.commit()

    # ============ User Account Management ============

    def create_account(self, user: User, account_data: UserAccountCreate) -> UserAccount:
        """Create a new financial account for user"""
        new_account = UserAccount(
            user_id=user.id,
            name=account_data.name,
            type=account_data.type,
            institution=account_data.institution,
            account_number_masked=account_data.account_number_masked,
            currency=account_data.currency,
            is_active=True
        )

        self.db.add(new_account)
        self.db.commit()
        self.db.refresh(new_account)
        return new_account

    def get_user_accounts(self, user: User) -> list:
        """Get all accounts for a user"""
        return self.db.query(UserAccount).filter(
            UserAccount.user_id == user.id,
            UserAccount.is_active == True
        ).all()

    def get_account_by_id(self, user: User, account_id: str) -> Optional[UserAccount]:
        """Get specific account by ID"""
        return self.db.query(UserAccount).filter(
            UserAccount.id == account_id,
            UserAccount.user_id == user.id
        ).first()

    def deactivate_account(self, user: User, account_id: str) -> UserAccount:
        """Deactivate a user account"""
        account = self.get_account_by_id(user, account_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        account.is_active = False
        self.db.commit()
        self.db.refresh(account)
        return account
