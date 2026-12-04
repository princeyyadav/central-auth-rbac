from fastapi import Depends
from app.core.db import AsyncSession, get_db
from app.repo.user_repo import UserRepo
from app.repo.session_repo import RefreshSessionRepo
from app.services.auth_service import AuthService

def get_auth_service(db: AsyncSession = Depends(get_db)):
    user_repo = UserRepo(db)
    session_repo = RefreshSessionRepo(db)
    return AuthService(user_repo, session_repo)
    