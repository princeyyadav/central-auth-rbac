from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.db import get_db
from app.core.principal import Principal
from app.repo.role_repo import RoleRepo
from app.repo.permission_repo import PermissionRepo
from app.services.principal_service import PrincipalService


def get_principal_service(
    db: AsyncSession = Depends(get_db),
) -> PrincipalService:

    return PrincipalService(
        role_repo=RoleRepo(db),
        permission_repo=PermissionRepo(db),
    )


async def get_current_principal(
    current_user=Depends(get_current_user),
    principal_service: PrincipalService = Depends(
        get_principal_service
    ),
) -> Principal:

    return await principal_service.build_principal(current_user.id)