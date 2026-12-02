from fastapi import status

class AppError(Exception):
    status_code: int = status.HTTP_400_BAD_REQUEST
    error_code: str = "BAD_REQUEST"
    default_detail: str = "An error occured"

    def __init__(self, detail: str | None):
        self.detail = detail or self.default_detail
        super().__init__(self.detail)


class EmailAlreadyRegistered(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = "EMAIL_ALREADY_REGISTERED"
    default_detail = "Email already registered"


class UserNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "USER_NOT_FOUND"
    default_detail = "User not found"

class InvalidcredentialsError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "INVALID_CREDENTIALS"
    default_detail = "Invalid email or password"
