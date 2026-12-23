from uuid import UUID

from app.core.principal import Principal
from app.repo.role_repo import RoleRepo
from app.repo.permission_repo import PermissionRepo


class PrincipalService:

    def __init__(
        self,
        role_repo: RoleRepo,
        permission_repo: PermissionRepo,
    ):
        self.role_repo = role_repo
        self.permission_repo = permission_repo

    async def build_principal(
        self,
        user_id: UUID,
    ) -> Principal:

        roles = await self.role_repo.get_user_roles(user_id)

        permissions = await self.permission_repo.get_user_permissions(
            user_id
        )

        return Principal(
            user_id=user_id,
            roles=frozenset(roles),
            permissions=frozenset(permissions),
        )