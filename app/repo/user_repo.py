import uuid
from sqlalchemy import select, insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User

class UserRepo:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id:uuid.UUID) -> User | None:
        query = select(User).where(User.id==user_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_email(self, email:str) -> User | None:
        query = select(User).where(User.email==email)

        result = await self.db.execute(query)

        return result.scalar_one_or_none()
    
    async def create_user(self, email:str, password_hash: str):
        user = User(
            email=email,
            password_hash=password_hash,
        )

        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user