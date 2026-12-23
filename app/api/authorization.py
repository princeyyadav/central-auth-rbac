from fastapi import Depends

from app.core.principal import Principal
from app.services.authorization_service import AuthorizationService
from app.api.principal import get_current_principal


def get_authorization_service() -> AuthorizationService:
    return AuthorizationService()


def require_permission(permission: str):

    async def permission_checker(
        principal: Principal = Depends(get_current_principal),
        authorization_service: AuthorizationService = Depends(
            get_authorization_service
        ),
    ) -> Principal:

        authorization_service.require_permission(
            principal,
            permission,
        )

        return principal

    return permission_checker


def require_role(role: str):

    async def role_checker(
        principal: Principal = Depends(get_current_principal),
        authorization_service: AuthorizationService = Depends(
            get_authorization_service
        ),
    ) -> Principal:

        authorization_service.require_role(
            principal,
            role,
        )

        return principal

    return role_checker