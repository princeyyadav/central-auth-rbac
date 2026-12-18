from fastapi import FastAPI
from app.api.routes.auth import router as auth_router
from app.api.routes.rbac.roles import router as roles_router
from app.api.routes.rbac.permissions import router as permission_router
from app.core.exception_handlers import register_exception_handlers



app = FastAPI()

app.include_router(auth_router)
app.include_router(roles_router)
app.include_router(permission_router)

register_exception_handlers(app)




