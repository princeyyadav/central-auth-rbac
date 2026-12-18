
from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import datetime
from app.constants.messages import RBACMessages


class CreatePermissionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100)


class PermissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    created_at: datetime


class GetAllPermissionsResponse(BaseModel):
    permissions: list[PermissionResponse]


class DeletePermissionResponse(BaseModel):
    message: str = RBACMessages.PERMISSION_DELETED
