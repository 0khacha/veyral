"""
Authentication Routes

Endpoints for user registration, login, and token management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.models.database import get_db, User
from backend.models.schemas import UserCreate, UserLogin, UserResponse, Token, UserUpdate
from backend.services import auth_service
from backend.dependencies.auth import get_current_user
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/auth", tags=["Authentication"])


class VerifyRequest(BaseModel):
    email: EmailStr
    otp: str


class ResendRequest(BaseModel):
    email: EmailStr


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user account and send verification email.
    If user exists but is not verified, updates password and resends OTP.
    """
    # 1. Check if user already exists
    existing_user = auth_service.get_user_by_email(db, user.email)
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    db_user = auth_service.create_user(db, user)
    
    # Verification removed - removed OTP generation and email sending
    
    return {
        "message": "User registered successfully.",
        "user_id": db_user.id,
        "email": db_user.email
    }


@router.post("/verify-email")
def verify_email(data: VerifyRequest, db: Session = Depends(get_db)):
    """
    Verify email with OTP code.
    """
    # 1. Verify OTP
    # is_valid = otp_service.otp_service.verify_otp(data.email, data.otp)
    # if not is_valid:
    #     raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        
    # 2. Activate user
    # user = auth_service.get_user_by_email(db, data.email)
    # if not user:
    #     raise HTTPException(status_code=404, detail="User not found")
        
    # if user.is_verified:
    #     return {"message": "Email already verified"}
        
    # user.is_verified = True
    # user.is_active = True
    # db.commit()
    
    return {"message": "Email verification disabled. You can can login immediately."}


@router.post("/resend-otp")
def resend_otp(data: ResendRequest, db: Session = Depends(get_db)):
    """
    Resend verification OTP.
    """
    # user = auth_service.get_user_by_email(db, data.email)
    # if not user:
    #     raise HTTPException(status_code=404, detail="User not found")
        
    # if user.is_verified:
    #     return {"message": "Email already verified"}
        
    # otp = otp_service.otp_service.create_otp(data.email)
    # email_service.email_service.send_verification_email(data.email, otp)
    
    return {"message": "Verification not required."}


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Login with email and password.
    
    Returns JWT access and refresh tokens.
    """
    return auth_service.login_user(db, credentials.email, credentials.password)


@router.post("/refresh", response_model=Token)
def refresh_token(token_data: dict, db: Session = Depends(get_db)):
    """
    Refresh access token using refresh token.
    """
    refresh_token = token_data.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=400, detail="Missing refresh_token")
    # Verify refresh token
    token_data = auth_service.verify_token(refresh_token, token_type="refresh")
    
    if not token_data.user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Get user
    user = auth_service.get_user_by_id(db, token_data.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Create new tokens
    access_token = auth_service.create_access_token(data={"sub": user.id})
    new_refresh_token = auth_service.create_refresh_token(data={"sub": user.id})
    
    return Token(
        access_token=access_token,
        refresh_token=new_refresh_token
    )


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: UserResponse = Depends(get_current_user)):
    """
    Get current authenticated user information.
    """
    return current_user


@router.put("/me", response_model=UserResponse)
def update_user_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user profile.
    """
    if update_data.full_name is not None:
        current_user.full_name = update_data.full_name
    
    if update_data.gender is not None:
        current_user.gender = update_data.gender
        
    if update_data.password is not None:
        current_user.password_hash = auth_service.get_password_hash(update_data.password)
        
    db.commit()
    db.refresh(current_user)
    return current_user
