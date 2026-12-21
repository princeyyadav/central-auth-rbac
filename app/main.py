from fastapi import FastAPI
from app.api.routes.auth import router as auth_router
from app.api.routes.rbac.roles import router as roles_router
from app.api.routes.rbac.permissions import router as permission_router
from app.core.exception_handlers import register_exception_handlers
from app.api.routes.rbac.role_permissions import router as role_permissions_router
from app.api.routes.rbac.user_roles import router as user_role_router


app = FastAPI()

app.include_router(auth_router)
app.include_router(roles_router)
app.include_router(permission_router)
app.include_router(role_permissions_router)
app.include_router(user_role_router)

register_exception_handlers(app)




