
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_current_user, get_role_permission_service
from app.schemas.rbac.role_permissions import (
    AssignPermissionsRequest,
    RemovePermissionsRequest,
    GetRolePermissionsResponse,
    RolePermissionsOperationResponse,
)
from app.services.role_permission_service import RolePermissionService


router = APIRouter(
    prefix="/rbac/roles",
    tags=["Role Permissions"],
)


@router.post(
    "/{role_id}/permissions/",
    response_model=RolePermissionsOperationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def assign_permissions(
    role_id: UUID,
    request: AssignPermissionsRequest,
    current_user=Depends(get_current_user),
    service: RolePermissionService = Depends(get_role_permission_service),
):
    return await service.assign_permissions(
        role_id,
        request.permission_ids,
    )


@router.get(
    "/{role_id}/permissions/",
    response_model=GetRolePermissionsResponse,
    status_code=status.HTTP_200_OK,
)
async def get_role_permissions(
    role_id: UUID,
    current_user=Depends(get_current_user),
    service: RolePermissionService = Depends(get_role_permission_service),
):
    return await service.get_role_permissions(role_id)


@router.delete(
    "/{role_id}/permissions/",
    response_model=RolePermissionsOperationResponse,
    status_code=status.HTTP_200_OK,
)
async def remove_permissions(
    role_id: UUID,
    request: RemovePermissionsRequest,
    current_user=Depends(get_current_user),
    service: RolePermissionService = Depends(get_role_permission_service),
):
    return await service.remove_permissions(
        role_id,
        request.permission_ids,
    )
