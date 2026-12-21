
import uuid

import pytest

from app.repo.role_permission_repo import RolePermissionRepo
from app.constants.error_codes import ErrorCode


# --------------------------------------------------
# Helpers
# --------------------------------------------------

async def get_auth_headers(client):
    email = f"{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"

    signup_response = await client.post(
        "/auth/signup",
        json={
            "email": email,
            "password": password,
        },
    )
    assert signup_response.status_code in (200, 201)

    login_response = await client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )
    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {access_token}"
    }


async def create_role(client, headers):
    name = f"test-role-{uuid.uuid4().hex[:10]}"

    response = await client.post(
        "/rbac/roles/",
        json={
            "name": name,
            "description": "Role permission test",
        },
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()


async def create_permission(client, headers):
    name = f"user:read:{uuid.uuid4().hex[:10]}"

    response = await client.post(
        "/rbac/permissions/",
        json={
            "name": name,
        },
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()


# --------------------------------------------------
# Assign permissions
# --------------------------------------------------

@pytest.mark.asyncio
async def test_assign_single_permission(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)
    permission = await create_permission(client, headers)

    response = await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [permission["id"]],
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["role_id"] == role["id"]
    assert data["permission_ids"] == [permission["id"]]
    assert data["count"] == 1


@pytest.mark.asyncio
async def test_assign_multiple_permissions(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    permission_1 = await create_permission(client, headers)
    permission_2 = await create_permission(client, headers)
    permission_3 = await create_permission(client, headers)

    permission_ids = [
        permission_1["id"],
        permission_2["id"],
        permission_3["id"],
    ]

    response = await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={"permission_ids": permission_ids},
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["role_id"] == role["id"]
    assert set(data["permission_ids"]) == set(permission_ids)
    assert data["count"] == 3


@pytest.mark.asyncio
async def test_assign_already_assigned_permission(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)
    permission = await create_permission(client, headers)

    payload = {
        "permission_ids": [permission["id"]],
    }

    first_response = await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json=payload,
        headers=headers,
    )

    assert first_response.status_code == 201

    second_response = await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json=payload,
        headers=headers,
    )

    assert second_response.status_code == 409


@pytest.mark.asyncio
async def test_assign_permissions_to_nonexistent_role(client):
    headers = await get_auth_headers(client)

    permission = await create_permission(client, headers)

    response = await client.post(
        f"/rbac/roles/{uuid.uuid4()}/permissions/",
        json={
            "permission_ids": [permission["id"]],
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == ErrorCode.ROLE_NOT_FOUND


@pytest.mark.asyncio
async def test_assign_nonexistent_permission(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    response = await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [str(uuid.uuid4())],
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == ErrorCode.PERMISSION_NOT_FOUND


@pytest.mark.asyncio
async def test_assign_permissions_with_duplicate_ids(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)
    permission = await create_permission(client, headers)

    response = await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [
                permission["id"],
                permission["id"],
            ],
        },
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_assign_permissions_with_empty_list(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    response = await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [],
        },
        headers=headers,
    )

    assert response.status_code == 422


# --------------------------------------------------
# Get role permissions
# --------------------------------------------------

@pytest.mark.asyncio
async def test_get_role_permissions(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    permission_1 = await create_permission(client, headers)
    permission_2 = await create_permission(client, headers)

    await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [
                permission_1["id"],
                permission_2["id"],
            ],
        },
        headers=headers,
    )

    response = await client.get(
        f"/rbac/roles/{role['id']}/permissions/",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert set(data["permissions"]) == {
        permission_1["name"],
        permission_2["name"],
    }


@pytest.mark.asyncio
async def test_get_role_permissions_when_empty(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    response = await client.get(
        f"/rbac/roles/{role['id']}/permissions/",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["permissions"] == []


@pytest.mark.asyncio
async def test_get_permissions_for_nonexistent_role(client):
    headers = await get_auth_headers(client)

    response = await client.get(
        f"/rbac/roles/{uuid.uuid4()}/permissions/",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == ErrorCode.ROLE_NOT_FOUND


# --------------------------------------------------
# Remove permissions
# --------------------------------------------------

@pytest.mark.asyncio
async def test_remove_single_permission(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)
    permission = await create_permission(client, headers)

    await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [permission["id"]],
        },
        headers=headers,
    )

    response = await client.request(
        "DELETE",
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [permission["id"]],
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["count"] == 1

    get_response = await client.get(
        f"/rbac/roles/{role['id']}/permissions/",
        headers=headers,
    )

    assert get_response.status_code == 200
    assert get_response.json()["permissions"] == []


@pytest.mark.asyncio
async def test_remove_multiple_permissions(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    permission_1 = await create_permission(client, headers)
    permission_2 = await create_permission(client, headers)

    permission_ids = [
        permission_1["id"],
        permission_2["id"],
    ]

    await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={"permission_ids": permission_ids},
        headers=headers,
    )

    response = await client.request(
        "DELETE",
        f"/rbac/roles/{role['id']}/permissions/",
        json={"permission_ids": permission_ids},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["count"] == 2
    assert set(response.json()["permission_ids"]) == set(permission_ids)


@pytest.mark.asyncio
async def test_remove_unassigned_permission(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)
    permission = await create_permission(client, headers)

    response = await client.request(
        "DELETE",
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [permission["id"]],
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == ErrorCode.PERMISSION_NOT_ASSIGNED


@pytest.mark.asyncio
async def test_remove_permissions_from_nonexistent_role(client):
    headers = await get_auth_headers(client)

    permission = await create_permission(client, headers)

    response = await client.request(
        "DELETE",
        f"/rbac/roles/{uuid.uuid4()}/permissions/",
        json={
            "permission_ids": [permission["id"]],
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == ErrorCode.ROLE_NOT_FOUND


@pytest.mark.asyncio
async def test_remove_nonexistent_permission(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    response = await client.request(
        "DELETE",
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [str(uuid.uuid4())],
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == ErrorCode.PERMISSION_NOT_FOUND


@pytest.mark.asyncio
async def test_remove_permissions_with_duplicate_ids(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)
    permission = await create_permission(client, headers)

    response = await client.request(
        "DELETE",
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [
                permission["id"],
                permission["id"],
            ],
        },
        headers=headers,
    )

    assert response.status_code == 422

@pytest.mark.asyncio
async def test_remove_permissions_with_empty_list(client):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    response = await client.request(
        "DELETE",
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [],
        },
        headers=headers,
    )

    assert response.status_code == 422


# --------------------------------------------------
# Atomic rollback - repository-level test
# --------------------------------------------------

@pytest.mark.asyncio
async def test_bulk_remove_repository_atomic_rollback(
    client,
    db_session,
):
    headers = await get_auth_headers(client)

    role = await create_role(client, headers)

    permission_1 = await create_permission(client, headers)
    permission_2 = await create_permission(client, headers)
    permission_3 = await create_permission(client, headers)

    # Assign only the first two permissions.
    await client.post(
        f"/rbac/roles/{role['id']}/permissions/",
        json={
            "permission_ids": [
                permission_1["id"],
                permission_2["id"],
            ],
        },
        headers=headers,
    )

    repo = RolePermissionRepo(db_session)

    # Attempt to remove three permissions, although only two exist.
    removed_ids = await repo.remove_permissions_from_role(
        uuid.UUID(role["id"]),
        [
            uuid.UUID(permission_1["id"]),
            uuid.UUID(permission_2["id"]),
            uuid.UUID(permission_3["id"]),
        ],
    )

    # Repository should roll back and return None.
    assert removed_ids is None

    # Verify that the original two associations still exist.
    assigned_ids = await repo.get_assigned_permission_ids(
        uuid.UUID(role["id"]),
        [
            uuid.UUID(permission_1["id"]),
            uuid.UUID(permission_2["id"]),
        ],
    )

    assert set(assigned_ids) == {
        uuid.UUID(permission_1["id"]),
        uuid.UUID(permission_2["id"]),
    }


# --------------------------------------------------
# Authentication
# --------------------------------------------------

@pytest.mark.asyncio
async def test_assign_permissions_without_authentication(client):
    response = await client.post(
        f"/rbac/roles/{uuid.uuid4()}/permissions/",
        json={
            "permission_ids": [str(uuid.uuid4())],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_role_permissions_without_authentication(client):
    response = await client.get(
        f"/rbac/roles/{uuid.uuid4()}/permissions/",
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_remove_permissions_without_authentication(client):
    response = await client.request(
        "DELETE",
        f"/rbac/roles/{uuid.uuid4()}/permissions/",
        json={
            "permission_ids": [str(uuid.uuid4())],
        },
    )

    assert response.status_code == 401
