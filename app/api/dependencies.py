import jwt
import uuid

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.db import AsyncSession, get_db

from app.repo.user_repo import UserRepo
from app.repo.session_repo import RefreshSessionRepo
from app.repo.role_repo import RoleRepo
from app.repo.permission_repo import PermissionRepo
from app.repo.role_permission_repo import RolePermissionRepo
from app.repo.user_role_repo import UserRoleRepo

from app.services.auth_service import AuthService
from app.services.role_service import RoleService
from app.services.permission_service import PermissionService
from app.services.role_permission_service import RolePermissionService
from app.services.user_role_service import UserRoleService

from app.core.config import settings
from app.core.security import decode_access_token
from app.core.exceptions import UserNotFoundError, UserInactiveError, InvalidAccessTokenError

bearer_scheme = HTTPBearer()
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), db:AsyncSession=Depends(get_db)):
    token = credentials.credentials

    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise InvalidAccessTokenError("Access token has expired")
    except jwt.InvalidTokenError:
        raise InvalidAccessTokenError()
    
    try:
        user_id = uuid.UUID(payload["sub"])
    except (KeyError, ValueError, TypeError):
        raise InvalidAccessTokenError()
    user = await UserRepo(db).get_by_id(user_id)

    if not user:
        raise InvalidAccessTokenError()
    if not user.is_active:
        raise UserInactiveError()
    return user

def get_auth_service(db: AsyncSession = Depends(get_db)):
    user_repo = UserRepo(db)
    session_repo = RefreshSessionRepo(db)
    return AuthService(user_repo, session_repo)

def get_role_service(db: AsyncSession = Depends(get_db)):
    role_repo = RoleRepo(db)
    return RoleService(role_repo)

def get_permission_service(
    db: AsyncSession = Depends(get_db),
) -> PermissionService:
    permission_repo = PermissionRepo(db)
    return PermissionService(permission_repo)

def get_role_permission_service(
    db: AsyncSession = Depends(get_db),
) -> RolePermissionService:
    role_repo = RoleRepo(db)
    permission_repo = PermissionRepo(db)
    role_permission_repo = RolePermissionRepo(db)
    return RolePermissionService(role_repo, permission_repo, role_permission_repo)

def get_user_role_service(
    db: AsyncSession = Depends(get_db),
) -> UserRoleService:
    user_repo = UserRepo(db)
    role_repo = RoleRepo(db)
    user_role_repo = UserRoleRepo(db)

    return UserRoleService(
        user_repo=user_repo,
        role_repo=role_repo,
        user_role_repo=user_role_repo,
    )