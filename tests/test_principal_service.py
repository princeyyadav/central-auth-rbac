from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.principal import Principal
from app.services.principal_service import PrincipalService


@pytest.fixture
def user_id():
    return uuid4()


@pytest.fixture
def role_repo():
    repo = MagicMock()
    repo.get_user_roles = AsyncMock()
    return repo


@pytest.fixture
def permission_repo():
    repo = MagicMock()
    repo.get_user_permissions = AsyncMock()
    return repo


@pytest.fixture
def principal_service(role_repo, permission_repo):
    return PrincipalService(
        role_repo=role_repo,
        permission_repo=permission_repo,
    )


@pytest.mark.asyncio
async def test_build_principal_without_roles(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.return_value = set()
    permission_repo.get_user_permissions.return_value = set()

    principal = await principal_service.build_principal(user_id)

    assert principal == Principal(
        user_id=user_id,
        roles=frozenset(),
        permissions=frozenset(),
    )


@pytest.mark.asyncio
async def test_build_principal_with_one_role(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.return_value = {"admin"}
    permission_repo.get_user_permissions.return_value = {
        "users:create",
        "users:read",
    }

    principal = await principal_service.build_principal(user_id)

    assert principal.user_id == user_id
    assert principal.roles == frozenset({"admin"})
    assert principal.permissions == frozenset({
        "users:create",
        "users:read",
    })


@pytest.mark.asyncio
async def test_build_principal_with_multiple_roles(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.return_value = {
        "admin",
        "support",
    }
    permission_repo.get_user_permissions.return_value = {
        "users:create",
        "users:read",
        "roles:read",
    }

    principal = await principal_service.build_principal(user_id)

    assert principal.roles == frozenset({"admin", "support"})
    assert principal.permissions == frozenset({
        "users:create",
        "users:read",
        "roles:read",
    })


@pytest.mark.asyncio
async def test_build_principal_with_overlapping_permissions(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.return_value = {
        "admin",
        "support",
    }

    # Repository returns a set, so duplicate permissions
    # are already eliminated at the repository boundary.
    permission_repo.get_user_permissions.return_value = {
        "users:read",
        "roles:read",
    }

    principal = await principal_service.build_principal(user_id)

    assert len(principal.permissions) == 2
    assert principal.permissions == frozenset({
        "users:read",
        "roles:read",
    })


@pytest.mark.asyncio
async def test_build_principal_with_role_but_no_permissions(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.return_value = {"viewer"}
    permission_repo.get_user_permissions.return_value = set()

    principal = await principal_service.build_principal(user_id)

    assert principal.roles == frozenset({"viewer"})
    assert principal.permissions == frozenset()


@pytest.mark.asyncio
async def test_build_principal_passes_user_id_to_repositories(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.return_value = {"admin"}
    permission_repo.get_user_permissions.return_value = {
        "users:read",
    }

    await principal_service.build_principal(user_id)

    role_repo.get_user_roles.assert_awaited_once_with(user_id)
    permission_repo.get_user_permissions.assert_awaited_once_with(
        user_id
    )


@pytest.mark.asyncio
async def test_build_principal_propagates_role_repository_error(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.side_effect = RuntimeError(
        "Database unavailable"
    )

    with pytest.raises(RuntimeError, match="Database unavailable"):
        await principal_service.build_principal(user_id)

    # Permission loading should not happen after the first failure.
    permission_repo.get_user_permissions.assert_not_awaited()


@pytest.mark.asyncio
async def test_build_principal_propagates_permission_repository_error(
    user_id,
    role_repo,
    permission_repo,
    principal_service,
):
    role_repo.get_user_roles.return_value = {"admin"}

    permission_repo.get_user_permissions.side_effect = RuntimeError(
        "Database unavailable"
    )

    with pytest.raises(RuntimeError, match="Database unavailable"):
        await principal_service.build_principal(user_id)