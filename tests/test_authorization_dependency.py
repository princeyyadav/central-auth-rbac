from uuid import uuid4

import pytest
from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from httpx import ASGITransport, AsyncClient


from app.api.authorization import (
    require_permission,
    require_role,
)
from app.api.principal import get_current_principal
from app.core.principal import Principal
from app.core.exceptions import PermissionDeniedError


@pytest.fixture
def app():
    app = FastAPI()

    @app.exception_handler(PermissionDeniedError)
    async def permission_denied_handler(request, exc):
        return JSONResponse(
            status_code=403,
            content={
                "detail": str(exc),
            },
        )
    return app


@pytest.fixture
def principal():
    return Principal(
        user_id=uuid4(),
        roles=frozenset({"admin"}),
        permissions=frozenset({
            "users:read",
            "users:create",
        }),
    )


@pytest.mark.asyncio
async def test_permission_dependency_allows_access(app, principal):
    app.dependency_overrides[get_current_principal] = (
        lambda: principal
    )

    @app.get("/test")
    async def test_endpoint(
        principal=Depends(require_permission("users:read")),
    ):
        return {"message": "allowed"}

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get("/test")

        assert response.status_code == 200
        assert response.json()["message"] == "allowed"

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_permission_dependency_denies_access(app, principal):
    app.dependency_overrides[get_current_principal] = (
        lambda: principal
    )

    @app.get("/test")
    async def test_endpoint(
        principal=Depends(require_permission("users:delete")),
    ):
        return {"message": "allowed"}

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get("/test")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_role_dependency_allows_access(app, principal):
    app.dependency_overrides[get_current_principal] = (
        lambda: principal
    )

    @app.get("/test")
    async def test_endpoint(
        principal=Depends(require_role("admin")),
    ):
        return {"message": "allowed"}

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get("/test")

        assert response.status_code == 200

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_role_dependency_denies_access(app, principal):
    app.dependency_overrides[get_current_principal] = (
        lambda: principal
    )

    @app.get("/test")
    async def test_endpoint(
        principal=Depends(require_role("super_admin")),
    ):
        return {"message": "allowed"}

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get("/test")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()