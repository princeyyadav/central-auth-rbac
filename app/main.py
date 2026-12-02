from fastapi import FastAPI
from app.api.routes.auth import router as auth_router
from app.schemas.auth import SignupRequest, SignupResponse
from app.core.exception_handlers import register_exception_handlers



app = FastAPI()

app.include_router(auth_router)

register_exception_handlers(app)




