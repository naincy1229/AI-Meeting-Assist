import uuid

from fastapi import HTTPException, status
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_email_verification_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.token import Token
from app.schemas.user import UserCreate
from app.services.email_service import EmailService


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.email_service = EmailService()

    def register(self, data: UserCreate) -> User:
        if self.users.get_by_email(data.email):
            raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
        user = self.users.create(data)
        token = create_email_verification_token(user.id)
        self.email_service.send_verification_email(user.email, user.full_name, token)
        return user

    def authenticate(self, email: str, password: str) -> User:
        user = self.users.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
        if not user.is_active:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is deactivated")
        return user

    def login(self, email: str, password: str) -> Token:
        user = self.authenticate(email, password)
        return Token(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )

    def refresh(self, refresh_token: str) -> Token:
        try:
            payload = decode_token(refresh_token, expected_type="refresh")
        except JWTError:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired refresh token")

        user_id = uuid.UUID(payload["sub"])
        user = self.users.get_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found or inactive")

        return Token(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )

    def verify_email(self, token: str) -> User:
        try:
            payload = decode_token(token, expected_type="email_verification")
        except JWTError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or expired verification token")

        user = self.users.get_by_id(uuid.UUID(payload["sub"]))
        if not user:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

        return self.users.update(user, {"is_email_verified": True})

    def forgot_password(self, email: str) -> None:
        user = self.users.get_by_email(email)
        if not user:
            # Don't leak whether an email exists
            return
        token = create_password_reset_token(user.id)
        self.email_service.send_password_reset_email(user.email, user.full_name, token)

    def reset_password(self, token: str, new_password: str) -> User:
        try:
            payload = decode_token(token, expected_type="password_reset")
        except JWTError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or expired reset token")

        user = self.users.get_by_id(uuid.UUID(payload["sub"]))
        if not user:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

        return self.users.set_password(user, new_password)

    def change_password(self, user: User, current_password: str, new_password: str) -> User:
        if not verify_password(current_password, user.hashed_password):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
        return self.users.set_password(user, new_password)
