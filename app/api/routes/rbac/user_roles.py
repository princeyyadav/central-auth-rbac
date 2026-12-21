from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_current_user, get_user_role_service
from app.schemas.rbac.user_roles import (
    AssignRolesRequest,
    GetUserRolesResponse,
    RemoveRolesRequest,
    UserRolesOperationResponse,
)
from app.services.user_role_service import UserRoleService


router = APIRouter(
    prefix="/rbac/users",
    tags=["User Roles"],
)


@router.post(
    "/{user_id}/roles/",
    response_model=UserRolesOperationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def assign_roles(
    user_id: UUID,
    request: AssignRolesRequest,
    current_user=Depends(get_current_user),
    service: UserRoleService = Depends(get_user_role_service),
):
    return await service.assign_roles(
        user_id,
        request.role_ids,
    )


@router.get(
    "/{user_id}/roles/",
    response_model=GetUserRolesResponse,
    status_code=status.HTTP_200_OK,
)
async def get_user_roles(
    user_id: UUID,
    current_user=Depends(get_current_user),
    service: UserRoleService = Depends(get_user_role_service),
):
    return await service.get_user_roles(user_id)


@router.delete(
    "/{user_id}/roles/",
    response_model=UserRolesOperationResponse,
    status_code=status.HTTP_200_OK,
)
async def remove_roles(
    user_id: UUID,
    request: RemoveRolesRequest,
    current_user=Depends(get_current_user),
    service: UserRoleService = Depends(get_user_role_service),
):
    return await service.remove_roles(
        user_id,
        request.role_ids,
    )