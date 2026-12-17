from fastapi import APIRouter, Depends, status
from app.api.dependencies import get_current_user, get_role_service
from app.services.role_service import RoleService
from app.schemas.rbac.roles import (
    CreateRoleRequest, CreateRoleResponse,
    GetRoleByIdResponse,
    GetAllRolesResponse,
    UpdateRoleRequest, UpdateRoleResponse,
    DeleteRoleResponse,
)

from uuid import UUID

router = APIRouter(
    prefix="/rbac/roles",
    tags=["Roles"],
)

@router.post(
    path="/",
    response_model=CreateRoleResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_role(
    request: CreateRoleRequest,
    current_user=Depends(get_current_user),
    role_service=Depends(get_role_service)
    ):
    role = await role_service.create_role(request.name, request.description)
    return role

@router.get(
    path="/{role_id}",
    response_model=GetRoleByIdResponse,
    status_code=status.HTTP_200_OK
)
async def get_role_by_id(
    role_id: UUID,
    current_user= Depends(get_current_user),
    role_service: RoleService = Depends(get_role_service)
    ):
    role = await role_service.get_role_by_id(role_id)
    return role

@router.get(
    path="/",
    response_model=GetAllRolesResponse,
    status_code=status.HTTP_200_OK
)
async def get_all_roles(
    current_user=Depends(get_current_user),
    role_service: RoleService=Depends(get_role_service)
    ):
    roles = await role_service.get_all_roles()
    return roles

@router.patch(
    path="/{role_id}",
    response_model = UpdateRoleResponse,
    status_code=status.HTTP_200_OK
    )
async def update_role(
    role_id: UUID,
    request: UpdateRoleRequest,
    current_user = Depends(get_current_user),
    role_service: RoleService = Depends(get_role_service)
    ):
    role = await role_service.update_role(role_id, request)
    return role

@router.delete(
    path="/{role_id}",
    response_model=DeleteRoleResponse,
    status_code=status.HTTP_200_OK
)
async def delete_role(
    role_id: UUID,
    current_user = Depends(get_current_user),
    role_service: RoleService = Depends(get_role_service)
):
    deleted = await role_service.delete_role(role_id)
    return {}

