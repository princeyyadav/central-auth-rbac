import uuid
import copy
from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.models.user import User
from app.models.refresh_sessions import RefreshSession
from app.repo.user_repo import UserRepo
from app.repo.session_repo import RefreshSessionRepo
from app.core.exceptions import EmailAlreadyRegistered, InvalidCredentialsError, InvalidRefreshTokenError, UserInactiveError
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
    decode_refresh_token,
    )
from app.constants.messages import AuthMessages

from sqlalchemy import inspect

class AuthService:

    def __init__(self, user_repo: UserRepo, session_repo: RefreshSessionRepo):
        self.user_repo = user_repo
        self.session_repo = session_repo

    async def signup(self, email: str, password: str) -> User:
        existing_user = await self.user_repo.get_by_email(email)

        if existing_user:
            raise EmailAlreadyRegistered("Email already registered")
        
        hashed_password = hash_password(password)

        user = await self.user_repo.create_user(email, hashed_password)
        return user
    
    async def login(self, email: str, password: str) -> dict:
        existing_user = await self.user_repo.get_by_email(email)
        if not existing_user:
            raise InvalidCredentialsError()
        
        if not verify_password(password, existing_user.password_hash):
            raise InvalidCredentialsError()
        
        access_token = create_access_token(existing_user.id)
        refresh_token = create_refresh_token(existing_user.id)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        await self.session_repo.create(
            user_id=existing_user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=expires_at
            )
        response = {
            "access_token": access_token,
            "refresh_token": refresh_token,
        }
        return response
    
    async def refresh(self, refresh_token: str) -> dict:

        payload = decode_refresh_token(refresh_token)

        try:
            user_id = uuid.UUID(payload["sub"])
        except (KeyError, ValueError, TypeError):
            raise InvalidRefreshTokenError(internal_detail="Error while fetching user_id from token")
        
        hashed_token = hash_refresh_token(refresh_token)
        row = await self.session_repo.get_token_by_token_hash(hashed_token)
        if not row:
            raise InvalidRefreshTokenError(internal_detail="Refresh session not found")
        
        session, user = row
        now = datetime.now(timezone.utc)
        if session.revoked_at is not None or session.expires_at <= now or session.user_id != user_id:
            raise InvalidRefreshTokenError(internal_detail="Refresh token revoked or expired.")
        
        if not user.is_active:
            raise UserInactiveError(internal_detail="Refresh token. belongs to inactive user")
        
        # rotate refresh token        
        access_token = create_access_token(session.user_id)
        new_refresh_token = create_refresh_token(session.user_id)
        
        new_session = RefreshSession(
            user_id=user_id,
            token_hash=hash_refresh_token(new_refresh_token),
            expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )
        await self.session_repo.rotate_refresh_token(session, new_session)
        return {
            "access_token": access_token,
            "refresh_token": new_refresh_token,
        }
    
    async def logout(self, user_id: uuid.UUID, refresh_token: str) -> dict:
        token_hash = hash_refresh_token(refresh_token)
        result = await self.session_repo.logout(user_id, token_hash)
        if not result:
            return {"message": AuthMessages.SESSION_NOT_REVOKED}
        return {}


    
        
        



