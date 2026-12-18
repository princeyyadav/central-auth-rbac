
from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.dependencies import get_permission_service, get_current_user
from app.schemas.permission import (
    CreatePermissionRequest,
    PermissionResponse,
    GetAllPermissionsResponse,
    DeletePermissionResponse,
)
from app.services.permission_service import PermissionService


router = APIRouter(
    prefix="/rbac/permissions",
    tags=["Permissions"],
)


@router.post(
    "/",
    response_model=PermissionResponse,
    status_code=201,
)
async def create_permission(
    request: CreatePermissionRequest,
    current_user=Depends(get_current_user),
    permission_service: PermissionService = Depends(get_permission_service),
):
    return await permission_service.create_permission(request.name)


@router.get(
    "/",
    response_model=GetAllPermissionsResponse,
    status_code=200,
)
async def list_all_permissions(
    current_user=Depends(get_current_user),
    permission_service: PermissionService = Depends(get_permission_service),
):
    return await permission_service.list_all_permissions()


@router.get(
    "/{permission_id}",
    response_model=PermissionResponse,
    status_code=200,
)
async def get_permission_by_id(
    permission_id: UUID,
    current_user=Depends(get_current_user),
    permission_service: PermissionService = Depends(get_permission_service),
):
    return await permission_service.get_permission_by_id(permission_id)


@router.delete(
    "/{permission_id}",
    response_model=DeletePermissionResponse,
    status_code=200,
)
async def delete_permission(
    permission_id: UUID,
    current_user=Depends(get_current_user),
    permission_service: PermissionService = Depends(get_permission_service),
):
    await permission_service.delete_permission(permission_id)
    return DeletePermissionResponse()
