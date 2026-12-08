from fastapi import APIRouter, status, Depends
from app.api.dependencies import get_auth_service, get_current_user
from app.schemas.auth import (
    SignupRequest, SignupResponse, LoginRequest, LoginResponse, RefreshRequest, RefreshResponse, LogoutRequest, LogoutResponse,
    )
                            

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

@router.post(
        "/login",
        response_model=LoginResponse,
        status_code=status.HTTP_200_OK
        )
async def login(request: LoginRequest, auth_service: AuthService = Depends(get_auth_service)):
    response = await auth_service.login(request.email, request.password)
    return response

@router.post(
        "/refresh",
        response_model=RefreshResponse,
        status_code=status.HTTP_200_OK
        )
async def refresh(request: RefreshRequest, auth_service: AuthService = Depends(get_auth_service)):
    response = await auth_service.refresh(request.refresh_token)
    return response

@router.post(
        "/logout",
        response_model=LogoutResponse,
        status_code=status.HTTP_200_OK
        )
async def logout(
    request: LogoutRequest,
    current_user=Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
    ):
    response = await auth_service.logout(current_user.id, request.refresh_token)
    return response

@router.get(
    "/me",
    response_model=SignupResponse,
    status_code=status.HTTP_200_OK
)
async def me(current_user=Depends(get_current_user)):
    return current_user