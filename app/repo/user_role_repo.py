from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Role
from app.models.user_role import UserRole


class UserRoleRepo:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def assign_roles_to_user(
        self,
        user_id: UUID,
        role_ids: list[UUID],
    ) -> None:
        user_roles = [
            UserRole(user_id=user_id, role_id=role_id)
            for role_id in role_ids
        ]

        self.db.add_all(user_roles)
        await self.db.commit()

    async def get_assigned_role_ids(
        self,
        user_id: UUID,
        role_ids: list[UUID],
    ) -> set[UUID]:
        query = select(UserRole.role_id).where(
            UserRole.user_id == user_id,
            UserRole.role_id.in_(role_ids),
        )

        result = await self.db.execute(query)
        return set(result.scalars().all())

    async def get_user_roles(
        self,
        user_id: UUID,
    ) -> list[dict]:
        query = (
            select(Role.id, Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user_id)
            .order_by(Role.name)
        )

        result = await self.db.execute(query)

        return [
            {"id": row.id, "name": row.name}
            for row in result.all()
        ]

    async def get_assigned_role_details(
        self,
        user_id: UUID,
        role_ids: list[UUID],
    ) -> list[dict]:
        query = (
            select(Role.id, Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(
                UserRole.user_id == user_id,
                UserRole.role_id.in_(role_ids),
            )
            .order_by(Role.name)
        )

        result = await self.db.execute(query)

        return [
            {"id": row.id, "name": row.name}
            for row in result.all()
        ]

    async def remove_roles_from_user(
        self,
        user_id: UUID,
        role_ids: list[UUID],
    ) -> list[UUID] | None:
        query = (
            delete(UserRole)
            .where(
                UserRole.user_id == user_id,
                UserRole.role_id.in_(role_ids),
            )
            .returning(UserRole.role_id)
        )

        result = await self.db.execute(query)
        removed_ids = list(result.scalars().all())

        # Protect against partial removal.
        if set(removed_ids) != set(role_ids):
            await self.db.rollback()
            return None

        await self.db.commit()
        return removed_ids