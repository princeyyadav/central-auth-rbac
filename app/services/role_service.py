from app.repo.role_repo import RoleRepo
from app.core.exceptions import RoleAlreadyExistsError, RoleNotFoundError, InvalidRoleUpdateError
from sqlalchemy.exc import IntegrityError
from uuid import UUID
from app.models import Role

class RoleService:

    def __init__(self, role_repo : RoleRepo):
        self.role_repo = role_repo

    async def create_role(self, name: str, description: str | None = None):
        try:
            role = await self.role_repo.create_role(role_name=name, description=description)
            return role
        except IntegrityError as exc:
            await self.role_repo.db.rollback()
            raise RoleAlreadyExistsError from exc
        
    async def get_role_by_id(self, role_id) -> Role:
        
        role = await self.role_repo.get_role_by_id(role_id)

        if role is None:
            raise RoleNotFoundError()
        return role

    async def get_all_roles(self):
        roles = await self.role_repo.get_all_roles()
        return {"roles": roles}
    
    async def update_role(self, role_id: UUID, request) -> Role:
        values = request.model_dump(exclude_unset=True)

        if not values:
            raise InvalidRoleUpdateError()
        try:
            role = await self.role_repo.update_role(role_id, values)
            if role is None:
                raise RoleNotFoundError()
            return role
        except IntegrityError as exc:
            await self.role_repo.db.rollback()

            original_error = exc.orig
            
            constraint_name = getattr(
                getattr(original_error, "__cause__", None),
                "constraint_name",
                None,
            )
            if constraint_name == "roles_name_key":
                raise RoleAlreadyExistsError() from exc

            raise

    
    async def delete_role(self, role_id: UUID):
        deleted = await self.role_repo.delete_role(role_id)
        if not deleted:
            raise RoleNotFoundError()
        return {}
    

     

