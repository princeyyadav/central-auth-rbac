import pytest

from app.core.exceptions import PermissionDeniedError
from app.core.principal import Principal
from app.services.authorization_service import AuthorizationService


@pytest.fixture
def authorization_service():
    return AuthorizationService()


@pytest.fixture
def principal():
    from uuid import uuid4

    return Principal(
        user_id=uuid4(),
        roles=frozenset({"admin", "support"}),
        permissions=frozenset({
            "users:create",
            "users:read",
            "roles:read",
        }),
    )


def test_has_permission_returns_true(
    authorization_service,
    principal,
):
    assert authorization_service.has_permission(
        principal,
        "users:create",
    ) is True


def test_has_permission_returns_false(
    authorization_service,
    principal,
):
    assert authorization_service.has_permission(
        principal,
        "users:delete",
    ) is False


def test_require_permission_succeeds(
    authorization_service,
    principal,
):
    authorization_service.require_permission(
        principal,
        "users:create",
    )


def test_require_permission_raises_error(
    authorization_service,
    principal,
):
    with pytest.raises(PermissionDeniedError):
        authorization_service.require_permission(
            principal,
            "users:delete",
        )


def test_has_role_returns_true(
    authorization_service,
    principal,
):
    assert authorization_service.has_role(
        principal,
        "admin",
    ) is True


def test_has_role_returns_false(
    authorization_service,
    principal,
):
    assert authorization_service.has_role(
        principal,
        "viewer",
    ) is False


def test_require_role_succeeds(
    authorization_service,
    principal,
):
    authorization_service.require_role(
        principal,
        "admin",
    )


def test_require_role_raises_error(
    authorization_service,
    principal,
):
    with pytest.raises(PermissionDeniedError):
        authorization_service.require_role(
            principal,
            "viewer",
        )


def test_empty_permissions_are_denied(
    authorization_service,
):
    from uuid import uuid4

    principal = Principal(
        user_id=uuid4(),
        roles=frozenset({"viewer"}),
        permissions=frozenset(),
    )

    assert authorization_service.has_permission(
        principal,
        "users:read",
    ) is False


def test_empty_roles_are_denied(
    authorization_service,
):
    from uuid import uuid4

    principal = Principal(
        user_id=uuid4(),
        roles=frozenset(),
        permissions=frozenset({"users:read"}),
    )

    assert authorization_service.has_role(
        principal,
        "admin",
    ) is False