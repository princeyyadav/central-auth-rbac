from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.constants.messages import RBACMessages
from app.core.exceptions import (
    PermissionAlreadyAssignedError,
    PermissionNotAssignedError,
    PermissionNotFoundError,
    RoleNotFoundError,
)
from app.repo.permission_repo import PermissionRepo
from app.repo.role_permission_repo import RolePermissionRepo
from app.repo.role_repo import RoleRepo


class RolePermissionService:

    def __init__(
        self,
        role_repo: RoleRepo,
        permission_repo: PermissionRepo,
        role_permission_repo: RolePermissionRepo,
    ):
        self.role_repo = role_repo
        self.permission_repo = permission_repo
        self.role_permission_repo = role_permission_repo

    async def assign_permissions(self, role_id: UUID, permission_ids: list[UUID]):
        await self._require_role(role_id)
        await self._require_permissions(permission_ids)

        assigned_ids = await self.role_permission_repo.get_assigned_permission_ids(
            role_id,
            permission_ids,
        )
        if assigned_ids:
            raise PermissionAlreadyAssignedError()

        try:
            _ = await self.role_permission_repo.assign_permissions_to_role(
                role_id,
                permission_ids,
            )
            return {
                "role_id": role_id,
                "permission_ids": permission_ids,
                "count": len(permission_ids),
                "message": RBACMessages.PERMISSIONS_ASSIGNED_TO_ROLE,
            }
        except IntegrityError as exc:
            await self.role_permission_repo.db.rollback()
            self._raise_assignment_integrity_error(exc)

    async def get_role_permissions(self, role_id: UUID):
        await self._require_role(role_id)

        permissions = await self.role_permission_repo.get_role_permissions(role_id)

        return {
            "permissions": permissions,
        }

    async def remove_permissions(self, role_id: UUID, permission_ids: list[UUID]):
        await self._require_role(role_id)
        await self._require_permissions(permission_ids)

        assigned_ids = await self.role_permission_repo.get_assigned_permission_ids(
            role_id,
            permission_ids,
        )
        if set(permission_ids) - set(assigned_ids):
            raise PermissionNotAssignedError()

        removed_ids = await self.role_permission_repo.remove_permissions_from_role(
            role_id,
            permission_ids,
        )

        if removed_ids is None or len(removed_ids) != len(permission_ids):
            raise PermissionNotAssignedError()

        return {
            "role_id": role_id,
            "permission_ids": removed_ids,
            "count": len(removed_ids),
            "message": RBACMessages.PERMISSIONS_REMOVED_FROM_ROLE,
        }

    async def _require_role(self, role_id: UUID) -> None:
        if await self.role_repo.get_role_by_id(role_id) is None:
            raise RoleNotFoundError()

    async def _require_permissions(self, permission_ids: list[UUID]) -> None:
        permissions = await self.permission_repo.get_permissions_by_ids(permission_ids)
        found_ids = {permission.id for permission in permissions}
        if set(permission_ids) - found_ids:
            raise PermissionNotFoundError()

    def _raise_assignment_integrity_error(self, exc: IntegrityError) -> None:
        # The pre-checks and the insert are separate statements. Postgres
        # reports which constraint lost that race.
        constraint_name = getattr(
            getattr(exc.orig, "__cause__", None),
            "constraint_name",
            None,
        )

        if constraint_name == "role_permissions_pkey":
            raise PermissionAlreadyAssignedError() from exc

        if constraint_name == "role_permissions_role_id_fkey":
            raise RoleNotFoundError() from exc

        if constraint_name == "role_permissions_permission_id_fkey":
            raise PermissionNotFoundError() from exc

        raise exc


