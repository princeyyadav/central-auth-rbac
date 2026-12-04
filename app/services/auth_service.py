from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.models.user import User
from app.repo.user_repo import UserRepo
from app.repo.session_repo import RefreshSessionRepo
from app.core.exceptions import EmailAlreadyRegistered, InvalidCredentialsError
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, hash_refresh_token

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
    
    async def login(self, email: str, password: str):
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


