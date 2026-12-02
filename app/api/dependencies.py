from fastapi import Depends
from app.core.db import AsyncSession, get_db
from app.repo.user_repo import UserRepo
from app.services.auth_service import AuthService

def get_auth_service(db: AsyncSession = Depends(get_db)):
    user_repo = UserRepo(db)
    return AuthService(user_repo)
    