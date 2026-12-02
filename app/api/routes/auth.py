from fastapi import APIRouter, status, Depends
from app.api.dependencies import get_auth_service
from app.schemas.auth import SignupRequest, SignupResponse
from app.services.auth_service import AuthService

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
    )

@router.post(
        "/signup",
        response_model=SignupResponse,
        status_code=status.HTTP_201_CREATED
        )
async def signup(request: SignupRequest, auth_service: AuthService =Depends(get_auth_service)):
    user = await auth_service.signup(email=request.email, password=request.password)
    return user

@router.post("/login")
async def login():
    pass

@router.post("/refresh")
async def refresh():
    pass