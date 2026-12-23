from uuid import uuid4
from unittest.mock import AsyncMock

import pytest
from fastapi import Depends, FastAPI
from httpx import ASGITransport, AsyncClient

from app.api.dependencies import get_current_user
from app.api.principal import (
    get_current_principal,
    get_principal_service,
)
from app.core.principal import Principal


@pytest.fixture
def app():
    return FastAPI()


@pytest.fixture
def current_user():
    class FakeUser:
        id = uuid4()

    return FakeUser()


@pytest.mark.asyncio
async def test_get_current_principal_success(app, current_user):
    principal_service = AsyncMock()

    expected_principal = Principal(
        user_id=current_user.id,
        roles=frozenset({"admin"}),
        permissions=frozenset({"users:read"}),
    )

    principal_service.build_principal.return_value = expected_principal

    app.dependency_overrides[get_current_user] = lambda: current_user
    app.dependency_overrides[get_principal_service] = (
        lambda: principal_service
    )

    @app.get("/test")
    async def test_endpoint(
        principal=Depends(get_current_principal),
    ):
        return {
            "user_id": str(principal.user_id),
            "roles": sorted(principal.roles),
            "permissions": sorted(principal.permissions),
        }

    try:
        async with AsyncClient(
            transport=ASGITransport(
                app=app,
                raise_app_exceptions=False,
            ),
            base_url="http://test",
        ) as client:
            response = await client.get("/test")

        assert response.status_code == 200
        assert response.json() == {
            "user_id": str(current_user.id),
            "roles": ["admin"],
            "permissions": ["users:read"],
        }

        principal_service.build_principal.assert_awaited_once_with(
            current_user.id
        )

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_current_principal_propagates_service_error(
    app,
    current_user,
):
    principal_service = AsyncMock()

    principal_service.build_principal.side_effect = RuntimeError(
        "Database unavailable"
    )

    app.dependency_overrides[get_current_user] = lambda: current_user
    app.dependency_overrides[get_principal_service] = (
        lambda: principal_service
    )

    @app.get("/test")
    async def test_endpoint(
        principal=Depends(get_current_principal),
    ):
        return {"user_id": str(principal.user_id)}

    try:
        async with AsyncClient(
            transport=ASGITransport(
                app=app,
                raise_app_exceptions=False,
            ),
            base_url="http://test",
        ) as client:
            response = await client.get("/test")

        assert response.status_code == 500

    finally:
        app.dependency_overrides.clear()