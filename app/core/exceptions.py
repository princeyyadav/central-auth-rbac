from fastapi import status
from app.constants.error_codes import ErrorCode

class AppError(Exception):
    status_code: int = status.HTTP_400_BAD_REQUEST
    error_code: str = ErrorCode.BAD_REQUEST
    default_detail: str = "An error occured"

    def __init__(self, detail: str | None = None, internal_detail: str | None = None):
        self.detail = detail or self.default_detail
        self.internal_detail = internal_detail
        super().__init__(self.detail)


class EmailAlreadyRegistered(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = ErrorCode.EMAIL_ALREADY_REGISTERED
    default_detail = "Email already registered"


class UserNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = ErrorCode.USER_NOT_FOUND
    default_detail = "User not found"

class InvalidCredentialsError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = ErrorCode.INVALID_CREDENTIALS
    default_detail = "Invalid email or password"

class InvalidAccessTokenError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = ErrorCode.INVALID_ACCESS_TOKEN
    default_detail = "Invalid or expired access token"

class UserInactiveError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = ErrorCode.USER_INACTIVE
    default_detail = "User is inactive"


class InvalidRefreshTokenError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = ErrorCode.INVALID_REFRESH_TOKEN
    default_detail = "Invalid or expired refresh token"


###################### ROLE #########################

class RoleAlreadyExistsError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = ErrorCode.ROLE_ALREADY_EXISTS
    default_detail = "Role already exists. Choose a different name."


class RoleNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = ErrorCode.ROLE_NOT_FOUND
    default_detail = "Role not found."


class InvalidRoleUpdateError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    error_code = ErrorCode.INVALID_ROLE_UPDATE
    default_detail = "Invalid role update. Either role name or description should be non null"


###### PERMISSIONS ####
class PermissionAlreadyExistsError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = ErrorCode.PERMISSION_ALREADY_EXISTS
    default_detail = "Role already exists. Choose a different name."


class PermissionNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = ErrorCode.PERMISSION_NOT_FOUND
    default_detail = "Role not found."


class PermissionAlreadyAssignedError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = ErrorCode.PERMISSION_ALREADY_ASSIGNED
    default_detail = "Permission is already assigned to this role."


class PermissionNotAssignedError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = ErrorCode.PERMISSION_NOT_ASSIGNED
    default_detail = "Permission is not assigned to this role."

## USER ROLES ######

class UserRoleAlreadyAssignedError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = ErrorCode.USER_ROLE_ALREADY_ASSIGNED
    default_detail = "Role is already assigned to this user."


class UserRoleNotAssignedError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = ErrorCode.USER_ROLE_NOT_ASSIGNED
    default_detail = "Role is not assigned to this user."

class PermissionDeniedError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = ErrorCode.PERMISSION_DENIED
    default_detail = "You do not have permission to perform this action."