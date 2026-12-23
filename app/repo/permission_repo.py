import uuid
from typing import Sequence
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.permission import Permission
from app.models.role_permission import RolePermission
from app.models.user_role import UserRole


class PermissionRepo:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_permission(self, name: str) -> Permission:
        permission = Permission(
            name=name
        )
        self.db.add(permission)
        await self.db.commit()
        await self.db.refresh(permission)
        return permission

    async def get_permission_by_id(self, permission_id: uuid.UUID) -> Permission | None:
        query = select(Permission).where(Permission.id==permission_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_permission_by_name(self, name: str) -> Permission | None:
        query = select(Permission).where(Permission.name == name)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def list_all_permissions(self) -> Sequence[Permission]:
        query = select(Permission).order_by(Permission.name)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def delete_permission(self, permission_id: uuid.UUID) -> bool:
        query = delete(Permission).where(Permission.id == permission_id)
        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount > 0 #type:ignore

    async def get_permissions_by_ids(
        self,
        permission_ids: list[uuid.UUID],
    ) -> list[Permission]:
        query = select(Permission).where(
            Permission.id.in_(permission_ids)
        )

        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_user_permissions(
        self,
        user_id: uuid.UUID,
    ) -> set[str]:
        query = (
            select(Permission.name)
            .join(
                RolePermission,
                RolePermission.permission_id == Permission.id,
            )
            .join(
                UserRole,
                UserRole.role_id == RolePermission.role_id,
            )
            .where(UserRole.user_id == user_id)
            .distinct()
        )
        result = await self.db.execute(query)
        return set(result.scalars().all())