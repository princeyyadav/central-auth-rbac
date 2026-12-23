from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from app.models.role import Role
from app.models import UserRole
import uuid

class RoleRepo:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_role(self, role_name: str, description: str | None = None):

        role = Role(
            name=role_name,
            description=description
        )
        self.db.add(role)
        await self.db.commit()
        await self.db.refresh(role)
        return role
    
    async def get_role_by_id(self, role_id: uuid.UUID) -> Role | None:
        query = select(Role).where(Role.id==role_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_roles_by_ids(self, role_ids: list[uuid.UUID]) -> list[Role]:
        query = select(Role).where(Role.id.in_(role_ids))

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_role_by_name(self, role_name:str) -> Role | None:
        query = select(Role).where(Role.name == role_name)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_all_roles(self):
        query = select(Role)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_role(self, role_id: uuid.UUID, values:dict) -> Role | None:
        query = update(Role).where(Role.id == role_id).values(**values).returning(Role)
        result = await self.db.execute(query)
        role = result.scalar_one_or_none()
        await self.db.commit()
        return role
        

    async def delete_role(self, role_id:uuid.UUID) -> bool:
        query = delete(Role).where(Role.id == role_id)

        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount > 0 # type: ignore
    
    async def get_user_roles(
        self,
        user_id: uuid.UUID,
    ) -> set[str]:
        query = (
            select(Role.name)
            .join(
                UserRole,
                UserRole.role_id == Role.id,
            )
            .where(UserRole.user_id == user_id)
            .distinct()
        )
        result = await self.db.execute(query)
        return set(result.scalars().all())

        

        