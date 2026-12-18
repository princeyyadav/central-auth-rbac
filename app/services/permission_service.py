
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.repo.permission_repo import PermissionRepo
from app.core.exceptions import (
    PermissionAlreadyExistsError,
    PermissionNotFoundError,
)


class PermissionService:

    def __init__(self, permission_repo: PermissionRepo):
        self.permission_repo = permission_repo

    async def create_permission(self, name: str):
        try:
            return await self.permission_repo.create_permission(name)

        except IntegrityError as exc:
            await self.permission_repo.db.rollback()

            original_error = exc.orig
            constraint_name = getattr(
                getattr(original_error, "__cause__", None),
                "constraint_name",
                None,
            )

            if constraint_name == "permissions_name_key":
                raise PermissionAlreadyExistsError() from exc

            raise

    async def get_permission_by_id(self, permission_id: UUID):
        permission = await self.permission_repo.get_permission_by_id(
            permission_id
        )

        if permission is None:
            raise PermissionNotFoundError()

        return permission

    async def list_all_permissions(self):
        permissions = await self.permission_repo.list_all_permissions()
        return {"permissions": permissions}

    async def delete_permission(self, permission_id: UUID):
        deleted = await self.permission_repo.delete_permission(
            permission_id
        )

        if not deleted:
            raise PermissionNotFoundError()

        return {}
