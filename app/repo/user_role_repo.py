from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.models import Role
import uuid
from app.models.user_role import UserRole

class UserRoleRepo:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def assign_role_to_user(self, role_id: uuid.UUID, user_id: uuid.UUID):
        user_role = UserRole(
            user_id=user_id,
            role_id=role_id,
        )
        self.db.add(user_role)
        await self.db.commit()
        return user_role

    async def remove_role_from_user(self, role_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        query = delete(UserRole).where(UserRole.role_id==role_id, UserRole.user_id==user_id)
        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount > 0 #type:ignore

    async def get_user_roles(self, user_id: uuid.UUID):
        query = (
            select(Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user_id)
        )
        result = await self.db.execute(query)
        return result.scalars().all()

    async def has_role(self, user_id: uuid.UUID, role_id:uuid.UUID) -> bool:
        query = select(UserRole).where(UserRole.user_id==user_id, UserRole.role_id == role_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None

    