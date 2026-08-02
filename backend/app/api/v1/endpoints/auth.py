from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.token import RefreshTokenRequest, Token
from app.schemas.user import (
    ForgotPasswordRequest,
    PasswordChange,
    ResetPasswordRequest,
    UserCreate,
    UserLogin,
    UserRead,
    VerifyEmailRequest,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)):
    return AuthService(db).register(data)


@router.post("/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    return AuthService(db).login(data.email, data.password)


@router.post("/refresh", response_model=Token)
def refresh(data: RefreshTokenRequest, db: Session = Depends(get_db)):
    return AuthService(db).refresh(data.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout():
    # Stateless JWT: logout is handled client-side by discarding tokens.
    # For server-side revocation, maintain a denylist of token jti in Redis.
    return None


@router.post("/verify-email", response_model=UserRead)
def verify_email(data: VerifyEmailRequest, db: Session = Depends(get_db)):
    return AuthService(db).verify_email(data.token)


@router.post("/forgot-password", status_code=status.HTTP_204_NO_CONTENT)
def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    AuthService(db).forgot_password(data.email)
    return None


@router.post("/reset-password", response_model=UserRead)
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    return AuthService(db).reset_password(data.token, data.new_password)


@router.post("/change-password", response_model=UserRead)
def change_password(data: PasswordChange, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return AuthService(db).change_password(user, data.current_password, data.new_password)


@router.get("/me", response_model=UserRead)
def get_me(user: User = Depends(get_current_user)):
    return user
