
import uuid

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Role, Permission
from app.models.role_permission import RolePermission


class RolePermissionRepo:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def assign_permission_to_role(self, role_id: uuid.UUID, permission_id: uuid.UUID):
        role_permission = RolePermission(
            role_id=role_id,
            permission_id=permission_id
        )
        self.db.add(role_permission)
        await self.db.commit()
        return role_permission

    async def remove_permission_from_role(self, role_id: uuid.UUID, permission_id: uuid.UUID) -> bool:
        query = delete(RolePermission).where(
            RolePermission.role_id == role_id,
            RolePermission.permission_id == permission_id
        )
        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount > 0 #type:ignore

    async def get_role_permissions(self, role_id: uuid.UUID) -> list[str]:
        query = (
            select(Permission.name)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .where(RolePermission.role_id == role_id)
        )
        result = await self.db.execute(query)
        return result.scalars().all() #type:ignore

    async def has_permission(self, role_id: uuid.UUID, permission_id: uuid.UUID) -> bool:
        query = select(RolePermission).where(
            RolePermission.role_id == role_id,
            RolePermission.permission_id == permission_id
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None
