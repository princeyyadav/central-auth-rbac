import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_
from sqlalchemy.engine import CursorResult

from app.models.refresh_sessions import RefreshSession
from app.models.user import User
from app.core.exceptions import InvalidRefreshTokenError

class RefreshSessionRepo:

    def __init__(self, db:AsyncSession):
        self.db = db

    async def create(self, user_id: uuid.UUID, token_hash: str, expires_at: datetime) -> RefreshSession:
        session = RefreshSession(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        return session
    
    async def get_token_by_token_hash(self, hashed_token: str) -> tuple[RefreshSession, User] | None:
        query = select(RefreshSession, User) \
        .join(User, RefreshSession.user_id == User.id) \
        .where(RefreshSession.token_hash==hashed_token)

        result = await self.db.execute(query)
        row = result.one_or_none()
        if not row:
            return None
        session, user = row
        return session, user
    
    async def rotate_refresh_token(self, old_session:RefreshSession, new_session:RefreshSession) -> None:
        now = datetime.now(timezone.utc)
        try:
            query = update(RefreshSession).where(
                and_(
                    RefreshSession.id == old_session.id,
                    RefreshSession.revoked_at.is_(None),
                    RefreshSession.expires_at > now
                )
            ).values(revoked_at=now)

            result = await self.db.execute(query)
            if result.rowcount != 1: # type: ignore
                raise InvalidRefreshTokenError(internal_detail="Concurrent refresh detected or session expired or already revoked")
            
            self.db.add(new_session)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

    async def logout(self, user_id: uuid.UUID, token_hash: str) -> bool:
        now = datetime.now(timezone.utc)
        query = update(RefreshSession).where(
            and_(
                RefreshSession.token_hash == token_hash,
                RefreshSession.user_id == user_id,
                RefreshSession.revoked_at.is_(None),
            )
        ).values(revoked_at=now)
        result = await self.db.execute(query)
        return result.rowcount > 0 # type: ignore