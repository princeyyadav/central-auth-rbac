from enum import StrEnum

class AuthMessages:
    LOGOUT_SUCCESSFUL = "Successfully logged out"
    SESSION_NOT_REVOKED = "Session not revoked"

class RBACMessages:
    ROLE_DELETED = "Role deleted."
    PERMISSION_DELETED = "Permission deleted successfully"
    PERMISSIONS_ASSIGNED_TO_ROLE = "Permissions assigned to role successfully"
    PERMISSIONS_REMOVED_FROM_ROLE = "Permissions removed from role successfully"