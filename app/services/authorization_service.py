from app.core.exceptions import PermissionDeniedError
from app.core.principal import Principal


class AuthorizationService:

    def has_permission(
        self,
        principal: Principal,
        permission: str,
    ) -> bool:
        return permission in principal.permissions

    def require_permission(
        self,
        principal: Principal,
        permission: str,
    ) -> None:
        if not self.has_permission(principal, permission):
            raise PermissionDeniedError()

    def has_role(
        self,
        principal: Principal,
        role: str,
    ) -> bool:
        return role in principal.roles

    def require_role(
        self,
        principal: Principal,
        role: str,
    ) -> None:
        if not self.has_role(principal, role):
            raise PermissionDeniedError()