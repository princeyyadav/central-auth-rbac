import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_sessions import RefreshSession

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