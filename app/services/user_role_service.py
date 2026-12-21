from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.constants.messages import RBACMessages
from app.core.exceptions import (
    RoleNotFoundError,
    UserNotFoundError,
    UserRoleAlreadyAssignedError,
    UserRoleNotAssignedError,
)
from app.repo.role_repo import RoleRepo
from app.repo.user_repo import UserRepo
from app.repo.user_role_repo import UserRoleRepo


class UserRoleService:

    def __init__(
        self,
        user_repo: UserRepo,
        role_repo: RoleRepo,
        user_role_repo: UserRoleRepo,
    ):
        self.user_repo = user_repo
        self.role_repo = role_repo
        self.user_role_repo = user_role_repo

    async def assign_roles(
        self,
        user_id: UUID,
        role_ids: list[UUID],
    ):
        await self._require_user(user_id)
        await self._require_roles(role_ids)

        assigned_ids = await self.user_role_repo.get_assigned_role_ids(
            user_id,
            role_ids,
        )

        if assigned_ids:
            raise UserRoleAlreadyAssignedError()

        try:
            await self.user_role_repo.assign_roles_to_user(
                user_id,
                role_ids,
            )
        except IntegrityError as exc:
            await self.user_role_repo.db.rollback()
            self._raise_assignment_integrity_error(exc)

        roles = await self.user_role_repo.get_assigned_role_details(
            user_id,
            role_ids,
        )

        return {
            "user_id": user_id,
            "roles": roles,
            "count": len(roles),
            "message": RBACMessages.ROLES_ASSIGNED_TO_USER,
        }

    async def get_user_roles(self, user_id: UUID):
        await self._require_user(user_id)

        roles = await self.user_role_repo.get_user_roles(user_id)

        return {
            "roles": roles,
        }

    async def remove_roles(
        self,
        user_id: UUID,
        role_ids: list[UUID],
    ):
        await self._require_user(user_id)
        await self._require_roles(role_ids)

        assigned_ids = await self.user_role_repo.get_assigned_role_ids(
            user_id,
            role_ids,
        )

        if set(role_ids) - assigned_ids:
            raise UserRoleNotAssignedError()

        # Fetch details before deleting the association rows.
        roles = await self.user_role_repo.get_assigned_role_details(
            user_id,
            role_ids,
        )

        removed_ids = await self.user_role_repo.remove_roles_from_user(
            user_id,
            role_ids,
        )

        if removed_ids is None or len(removed_ids) != len(role_ids):
            raise UserRoleNotAssignedError()

        return {
            "user_id": user_id,
            "roles": roles,
            "count": len(roles),
            "message": RBACMessages.ROLES_REMOVED_FROM_USER,
        }

    async def _require_user(self, user_id: UUID):
        user = await self.user_repo.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError()

    async def _require_roles(self, role_ids: list[UUID]):
        roles = await self.role_repo.get_roles_by_ids(role_ids)

        found_ids = {role.id for role in roles}

        if set(role_ids) - found_ids:
            raise RoleNotFoundError()

    def _raise_assignment_integrity_error(self, exc: IntegrityError):
        constraint_name = getattr(
            getattr(exc.orig, "__cause__", None),
            "constraint_name",
            None,
        )

        if constraint_name == "user_roles_pkey":
            raise UserRoleAlreadyAssignedError() from exc

        if constraint_name == "user_roles_user_id_fkey":
            raise UserNotFoundError() from exc

        if constraint_name == "user_roles_role_id_fkey":
            raise RoleNotFoundError() from exc

        raise exc