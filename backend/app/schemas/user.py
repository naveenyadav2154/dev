from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ============== User Base Schemas ==============

class UserBase(BaseModel):
    """Base user schema with common fields"""
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, max_length=200)

    def validate_email_or_phone(self):
        """Ensure either email or phone is provided"""
        if not self.email and not self.phone:
            raise ValueError("Either email or phone must be provided")
        return self


class UserProfile(BaseModel):
    """User profile information"""
    phone: Optional[str] = Field(None, max_length=50)
    currency: str = Field(default="USD", max_length=10)
    timezone: str = Field(default="UTC", max_length=50)


# ============== Request Schemas ==============

class UserCreate(UserBase, UserProfile):
    """Schema for user registration - allows email or phone"""
    password: str = Field(..., min_length=8, max_length=100)

    class Config:
        validate_assignment = True


class UserLogin(BaseModel):
    """Schema for user login"""
    username: str
    password: str


class UserUpdate(BaseModel):
    """Schema for updating user profile"""
    full_name: Optional[str] = Field(None, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    currency: Optional[str] = Field(None, max_length=10)
    timezone: Optional[str] = Field(None, max_length=50)


class PasswordChange(BaseModel):
    """Schema for changing password"""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)


# ============== Response Schemas ==============

class UserResponse(UserBase, UserProfile):
    """Schema for user response (excludes sensitive data)"""
    id: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        orm_mode = True


class UserInDB(UserResponse):
    """Schema for user in database (includes hashed password)"""
    hashed_password: str


# ============== Account Schemas ==============

class UserAccountCreate(BaseModel):
    """Schema for creating a new account"""
    name: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)  # checking, savings, credit, etc.
    institution: Optional[str] = Field(None, max_length=100)
    account_number_masked: Optional[str] = Field(None, max_length=20)
    currency: str = Field(default="USD", max_length=10)


class UserAccountResponse(UserAccountCreate):
    """Schema for account response"""
    id: str
    user_id: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True


# ============== Auth Response Schemas ==============

class Token(BaseModel):
    """Schema for token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenPayload(BaseModel):
    """Schema for token payload"""
    sub: Optional[str] = None  # user_id
    exp: Optional[datetime] = None
    type: Optional[str] = None


class AuthResponse(BaseModel):
    """Schema for authentication response"""
    user: UserResponse
    tokens: Token


# ============== List Response Schemas ==============

class UserAccountList(BaseModel):
    """Schema for list of user accounts"""
    accounts: List[UserAccountResponse]
    count: int
