from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from app.models.role import Role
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

    async def get_role_by_name(self, role_name:str) -> Role | None:
        query = select(Role).where(Role.name == role_name)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def list_all_roles(self):
        query = select(Role)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_role(self, description: str | None, role_name: str | None, role_id: uuid.UUID) -> bool:
        values = {}
        if role_name is not None:
            values["name"] = role_name
        if description is not None:
            values["description"] = description

        query = update(Role).where(Role.id == role_id).values(**values).returning(Role.id)
        result = await self.db.execute(query)
        updated_role_id = result.scalar_one_or_none()
        await self.db.commit()
        return updated_role_id is not None
        

    async def delete_role(self, role_id:uuid.UUID):
        query = delete(Role).where(Role.id == role_id)

        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount > 0 # type: ignore

        

        