
class RBACPermissions:

    # User management
    USERS_CREATE = "users:create"
    USERS_READ = "users:read"
    USERS_UPDATE = "users:update"
    USERS_DELETE = "users:delete"

    # Role management
    ROLES_CREATE = "roles:create"
    ROLES_READ = "roles:read"
    ROLES_UPDATE = "roles:update"
    ROLES_DELETE = "roles:delete"

    # Permission management
    PERMISSIONS_CREATE = "permissions:create"
    PERMISSIONS_READ = "permissions:read"
    PERMISSIONS_DELETE = "permissions:delete"

    # User-role management
    USER_ROLES_READ = "users:roles:read"
    USER_ROLES_MANAGE = "users:roles:manage"

    # Role-permission management
    ROLE_PERMISSIONS_READ = "roles:permissions:read"
    ROLE_PERMISSIONS_MANAGE = "roles:permissions:manage"
