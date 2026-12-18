# tests/test_permissions.py

import uuid

import pytest
from sqlalchemy import select, delete

from app.models import Permission, Role, RolePermission


BASE_URL = "/rbac/permissions/"
AUTH_SIGNUP_URL = "/auth/signup"
AUTH_LOGIN_URL = "/auth/login"

TEST_PASSWORD = "StrongPass123!"


async def get_auth_headers(client):
    email = f"{uuid.uuid4()}@example.com"

    signup_response = await client.post(
        AUTH_SIGNUP_URL,
        json={
            "email": email,
            "password": TEST_PASSWORD,
        },
    )

    assert signup_response.status_code == 201, signup_response.text

    login_response = await client.post(
        AUTH_LOGIN_URL,
        json={
            "email": email,
            "password": TEST_PASSWORD,
        },
    )

    assert login_response.status_code == 200, login_response.text

    access_token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {access_token}"}


async def create_permission(client, headers, name="user:read"):
    return await client.post(
        BASE_URL,
        json={"name": name},
        headers=headers,
    )


# --------------------------------------------------
# CREATE PERMISSION
# --------------------------------------------------


@pytest.mark.asyncio
async def test_create_permission_success(client):
    headers = await get_auth_headers(client)

    response = await create_permission(
        client,
        headers,
        "user:read",
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["name"] == "user:read"
    assert data["created_at"] is not None

@pytest.mark.asyncio
async def test_create_duplicate_permission(client):
    headers = await get_auth_headers(client)
    permission_name = f"user:read:{uuid.uuid4()}"

    first_response = await create_permission(
        client, headers, permission_name
    )
    assert first_response.status_code == 201, first_response.text

    second_response = await create_permission(
        client, headers, permission_name
    )
    assert second_response.status_code == 409


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": ""},
        {"name": "a"},
        {"name": "x" * 101},
        {"name": None},
    ],
)
@pytest.mark.asyncio
async def test_create_permission_invalid_payload(client, payload):
    headers = await get_auth_headers(client)

    response = await client.post(
        BASE_URL,
        json=payload,
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_permission_without_authentication(client):
    response = await client.post(
        BASE_URL,
        json={"name": "user:read"},
    )

    assert response.status_code == 401


# --------------------------------------------------
# GET PERMISSION BY ID
# --------------------------------------------------


@pytest.mark.asyncio
async def test_get_permission_by_id_success(client):
    headers = await get_auth_headers(client)

    permission_name = f"user:read:{uuid.uuid4()}"
    create_response = await create_permission(
        client,
        headers,
        permission_name,
    )
    assert create_response.status_code == 201
    permission_id = create_response.json()["id"]

    response = await client.get(
        f"{BASE_URL}{permission_id}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == permission_id
    assert data["name"] == permission_name


@pytest.mark.asyncio
async def test_get_permission_by_id_not_found(client):
    headers = await get_auth_headers(client)

    permission_id = uuid.uuid4()

    response = await client.get(
        f"{BASE_URL}{permission_id}",
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_permission_with_invalid_uuid(client):
    headers = await get_auth_headers(client)

    response = await client.get(
        f"{BASE_URL}invalid-uuid",
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_permission_without_authentication(client):
    response = await client.get(
        f"{BASE_URL}{uuid.uuid4()}",
    )

    assert response.status_code == 401


# --------------------------------------------------
# LIST ALL PERMISSIONS
# --------------------------------------------------


@pytest.mark.asyncio
async def test_list_all_permissions_success(client):
    headers = await get_auth_headers(client)

    await create_permission(client, headers, "user:read")
    await create_permission(client, headers, "user:write")

    response = await client.get(
        BASE_URL,
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert "permissions" in data

    permission_names = [p["name"] for p in data["permissions"]]

    assert "user:read" in permission_names
    assert "user:write" in permission_names


@pytest.mark.asyncio
async def test_list_all_permissions_without_authentication(client):
    response = await client.get(BASE_URL)

    assert response.status_code == 401


# --------------------------------------------------
# DELETE PERMISSION
# --------------------------------------------------


@pytest.mark.asyncio
async def test_delete_permission_success(client):
    headers = await get_auth_headers(client)
    permission_name = f"user:read:{uuid.uuid4()}"
    create_response = await create_permission(
        client,
        headers,
        permission_name,
    )

    permission_id = create_response.json()["id"]

    response = await client.delete(
        f"{BASE_URL}{permission_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert "message" in response.json()

    # Verify that the permission was deleted.
    get_response = await client.get(
        f"{BASE_URL}{permission_id}",
        headers=headers,
    )

    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_permission_not_found(client):
    headers = await get_auth_headers(client)

    response = await client.delete(
        f"{BASE_URL}{uuid.uuid4()}",
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_permission_with_invalid_uuid(client):
    headers = await get_auth_headers(client)

    response = await client.delete(
        f"{BASE_URL}invalid-uuid",
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_delete_permission_without_authentication(client):
    response = await client.delete(
        f"{BASE_URL}{uuid.uuid4()}",
    )

    assert response.status_code == 401


# --------------------------------------------------
# CASCADE DELETE
# --------------------------------------------------


@pytest.mark.asyncio
async def test_delete_permission_cascades_role_permissions(
    client,
    db_session,
):
    headers = await get_auth_headers(client)

    # Create a role and permission directly in the database.
    role = Role(name=f"test-role-{uuid.uuid4()}")

    permission = Permission(name=f"test:permission:{uuid.uuid4()}")

    db_session.add_all([role, permission])
    await db_session.flush()

    # Create role-permission association.
    association = RolePermission(
        role_id=role.id,
        permission_id=permission.id,
    )

    db_session.add(association)
    await db_session.commit()

    permission_id = permission.id
    role_permission_id = association.permission_id

    # Delete the permission through the API.
    response = await client.delete(
        f"{BASE_URL}{permission_id}",
        headers=headers,
    )

    assert response.status_code == 200

    # Verify that the association was also deleted.
    query = select(RolePermission).where(
        RolePermission.permission_id == role_permission_id
    )

    result = await db_session.execute(query)

    assert result.scalar_one_or_none() is None


# --------------------------------------------------
# DATABASE SESSION RECOVERY
# --------------------------------------------------


@pytest.mark.asyncio
async def test_session_works_after_duplicate_permission_error(client):
    headers = await get_auth_headers(client)
    permission_name = f"user:read:{uuid.uuid4()}"

    first_response = await create_permission(
        client, headers, permission_name
    )
    assert first_response.status_code == 201, first_response.text

    duplicate_response = await create_permission(
        client, headers, permission_name
    )
    assert duplicate_response.status_code == 409

    new_response = await create_permission(
        client, headers, f"user:write:{uuid.uuid4()}"
    )
    assert new_response.status_code == 201, new_response.text
