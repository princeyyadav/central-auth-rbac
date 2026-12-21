
import uuid

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Permission
from app.models.role_permission import RolePermission


class RolePermissionRepo:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def assign_permissions_to_role(
        self,
        role_id: uuid.UUID,
        permission_ids: list[uuid.UUID],
    ) -> list[RolePermission]:

        role_permissions = [
            RolePermission(
                role_id=role_id,
                permission_id=permission_id,
            )
            for permission_id in permission_ids
        ]

        self.db.add_all(role_permissions)
        await self.db.commit()

        return role_permissions

    async def get_role_permissions(
        self,
        role_id: uuid.UUID,
    ) -> list[str]:

        query = (
            select(Permission.name)
            .join(
                RolePermission,
                RolePermission.permission_id == Permission.id,
            )
            .where(RolePermission.role_id == role_id)
            .order_by(Permission.name)
        )

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_assigned_permission_ids(
        self,
        role_id: uuid.UUID,
        permission_ids: list[uuid.UUID],
    ) -> list[uuid.UUID]:

        query = select(RolePermission.permission_id).where(
            RolePermission.role_id == role_id,
            RolePermission.permission_id.in_(permission_ids),
        )

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def remove_permissions_from_role(
        self,
        role_id: uuid.UUID,
        permission_ids: list[uuid.UUID],
    ) -> list[uuid.UUID] | None:

        query = (
            delete(RolePermission)
            .where(
                RolePermission.role_id == role_id,
                RolePermission.permission_id.in_(permission_ids),
            )
            .returning(RolePermission.permission_id)
        )

        result = await self.db.execute(query)
        deleted_ids = list(result.scalars().all())

        # Ensure every requested association was deleted.
        if set(deleted_ids) != set(permission_ids):
            await self.db.rollback()
            return None

        await self.db.commit()
        return deleted_ids
