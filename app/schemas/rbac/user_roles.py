from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class AssignRolesRequest(BaseModel):
    role_ids: list[UUID] = Field(min_length=1)

    @field_validator("role_ids")
    @classmethod
    def validate_unique_role_ids(cls, value: list[UUID]) -> list[UUID]:
        if len(value) != len(set(value)):
            raise ValueError("Duplicate role IDs are not allowed")
        return value


class RemoveRolesRequest(BaseModel):
    role_ids: list[UUID] = Field(min_length=1)

    @field_validator("role_ids")
    @classmethod
    def validate_unique_role_ids(cls, value: list[UUID]) -> list[UUID]:
        if len(value) != len(set(value)):
            raise ValueError("Duplicate role IDs are not allowed")
        return value


class UserRoleResponse(BaseModel):
    id: UUID
    name: str


class GetUserRolesResponse(BaseModel):
    roles: list[UserRoleResponse]


class UserRolesOperationResponse(BaseModel):
    user_id: UUID
    roles: list[UserRoleResponse]
    count: int
    message: str