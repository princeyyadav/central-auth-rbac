
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class AssignPermissionsRequest(BaseModel):
    permission_ids: list[UUID] = Field(min_length=1)

    @field_validator("permission_ids")
    @classmethod
    def validate_unique_permission_ids(
        cls,
        value: list[UUID],
    ) -> list[UUID]:
        if len(value) != len(set(value)):
            raise ValueError("Duplicate permission IDs are not allowed")
        return value


class RemovePermissionsRequest(BaseModel):
    permission_ids: list[UUID] = Field(min_length=1)

    @field_validator("permission_ids")
    @classmethod
    def validate_unique_permission_ids(
        cls,
        value: list[UUID],
    ) -> list[UUID]:
        if len(value) != len(set(value)):
            raise ValueError("Duplicate permission IDs are not allowed")
        return value


class GetRolePermissionsResponse(BaseModel):
    permissions: list[str]


class RolePermissionsOperationResponse(BaseModel):
    role_id: UUID
    permission_ids: list[UUID]
    count: int
    message: str
