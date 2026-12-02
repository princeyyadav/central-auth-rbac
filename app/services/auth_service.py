from app.models.user import User
from app.repo.user_repo import UserRepo
from app.core.exceptions import EmailAlreadyRegistered
from app.core.security import hash_password

class AuthService:

    def __init__(self, user_repo: UserRepo):
        self.user_repo = user_repo


    async def signup(self, email: str, password: str) -> User:
        existing_user = await self.user_repo.get_by_email(email)

        if existing_user:
            raise EmailAlreadyRegistered("Email already registered")
        
        hashed_password = hash_password(password)

        user = await self.user_repo.create_user(email, hashed_password)
        return user
