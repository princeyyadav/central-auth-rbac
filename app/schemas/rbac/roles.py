from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from app.constants.messages import RBACMessages


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    created_at: datetime

class CreateRoleRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100) #role: HR
    description: str | None = Field(default=None, max_length=255)

class CreateRoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    created_at: datetime

class GetRoleByIdResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    created_at: datetime

class GetAllRolesResponse(BaseModel):
    roles: list[RoleResponse]

class UpdateRoleRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)

class UpdateRoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

class DeleteRoleResponse(BaseModel):

    message: str = RBACMessages.ROLE_DELETED


