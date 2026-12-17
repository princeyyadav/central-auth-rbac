
import uuid

import pytest
from sqlalchemy import delete, func, select

from app.models import (
    Role,
    User,
    Permission,
    UserRole,
    RolePermission,
)


BASE_URL = "/rbac/roles/"
AUTH_SIGNUP_URL = "/auth/signup"
AUTH_LOGIN_URL = "/auth/login"

TEST_PASSWORD = "StrongPass123!"


# --------------------------------------------------
# Helpers
# --------------------------------------------------

async def get_auth_headers(client):
    """Create a test user, log in, and return access-token headers."""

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


async def create_role(client, headers, name=None, description="Test role"):
    """Create a role through the API."""

    if name is None:
        name = f"role_{uuid.uuid4().hex[:10]}"

    return await client.post(
        BASE_URL,
        json={
            "name": name,
            "description": description,
        },
        headers=headers,
    )


# --------------------------------------------------
# CREATE ROLE
# POST /rbac/roles/
# --------------------------------------------------

@pytest.mark.asyncio
async def test_create_role_success(client):
    headers = await get_auth_headers(client)

    response = await create_role(
        client,
        headers,
        name="test_admin",
        description="Administrator role",
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "test_admin"
    assert data["description"] == "Administrator role"
    assert data["id"] is not None
    assert data["created_at"] is not None


@pytest.mark.asyncio
async def test_create_role_without_description(client):
    headers = await get_auth_headers(client)

    response = await client.post(
        BASE_URL,
        json={"name": f"role_{uuid.uuid4().hex[:10]}"},
        headers=headers,
    )

    assert response.status_code == 201
    assert response.json()["description"] is None


@pytest.mark.asyncio
async def test_create_duplicate_role(client):
    headers = await get_auth_headers(client)

    role_name = f"duplicate_{uuid.uuid4().hex[:10]}"

    first_response = await create_role(
        client, headers, name=role_name
    )
    assert first_response.status_code == 201

    second_response = await create_role(
        client, headers, name=role_name
    )

    assert second_response.status_code == 409


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({"name": "A"}, id="name_too_short"),
        pytest.param({"name": "A" * 101}, id="name_too_long"),
        pytest.param({"name": "valid_role", "description": "D" * 256}, id="desc_too_long"),
    ],
)
async def test_create_role_invalid_payload(client, payload):
    headers = await get_auth_headers(client)

    response = await client.post(
        BASE_URL,
        json=payload,
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_role_without_authentication(client):
    response = await client.post(
        BASE_URL,
        json={"name": "test_role"},
    )

    assert response.status_code == 401


# --------------------------------------------------
# GET ROLE BY ID
# GET /rbac/roles/{role_id}
# --------------------------------------------------

@pytest.mark.asyncio
async def test_get_role_by_id_success(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    role_id = create_response.json()["id"]

    response = await client.get(
        f"{BASE_URL}{role_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == role_id


@pytest.mark.asyncio
async def test_get_non_existent_role(client):
    headers = await get_auth_headers(client)

    response = await client.get(
        f"{BASE_URL}{uuid.uuid4()}",
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_role_with_invalid_uuid(client):
    headers = await get_auth_headers(client)

    response = await client.get(
        f"{BASE_URL}invalid-uuid",
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_role_without_authentication(client):
    response = await client.get(
        f"{BASE_URL}{uuid.uuid4()}"
    )

    assert response.status_code == 401


# --------------------------------------------------
# GET ALL ROLES
# GET /rbac/roles/
# --------------------------------------------------

@pytest.mark.asyncio
async def test_get_all_roles_success(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    assert create_response.status_code == 201

    response = await client.get(
        BASE_URL,
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert "roles" in data
    assert isinstance(data["roles"], list)

    role_ids = [role["id"] for role in data["roles"]]
    assert create_response.json()["id"] in role_ids


@pytest.mark.asyncio
async def test_get_all_roles_empty(client, db_session):
    headers = await get_auth_headers(client)

    # Remove existing associations before deleting roles.
    await db_session.execute(delete(UserRole))
    await db_session.execute(delete(RolePermission))
    await db_session.execute(delete(Role))
    await db_session.commit()

    response = await client.get(
        BASE_URL,
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["roles"] == []


@pytest.mark.asyncio
async def test_get_all_roles_without_authentication(client):
    response = await client.get(BASE_URL)

    assert response.status_code == 401


# --------------------------------------------------
# UPDATE ROLE
# PATCH /rbac/roles/{role_id}
# --------------------------------------------------

@pytest.mark.asyncio
async def test_update_role_name(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    role_id = create_response.json()["id"]

    new_name = f"updated_{uuid.uuid4().hex[:10]}"

    response = await client.patch(
        f"{BASE_URL}{role_id}",
        json={"name": new_name},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == new_name


@pytest.mark.asyncio
async def test_update_role_description(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    role_id = create_response.json()["id"]

    response = await client.patch(
        f"{BASE_URL}{role_id}",
        json={"description": "Updated description"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["description"] == "Updated description"


@pytest.mark.asyncio
async def test_update_role_name_and_description(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    role_id = create_response.json()["id"]

    new_name = f"updated_{uuid.uuid4().hex[:10]}"

    response = await client.patch(
        f"{BASE_URL}{role_id}",
        json={
            "name": new_name,
            "description": "Updated both fields",
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == new_name
    assert response.json()["description"] == "Updated both fields"


@pytest.mark.asyncio
async def test_update_role_clear_description(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(
        client,
        headers,
        description="Original description",
    )
    role_id = create_response.json()["id"]

    response = await client.patch(
        f"{BASE_URL}{role_id}",
        json={"description": None},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["description"] is None


@pytest.mark.asyncio
async def test_update_nonexistent_role(client):
    headers = await get_auth_headers(client)

    response = await client.patch(
        f"{BASE_URL}{uuid.uuid4()}",
        json={"name": "updated_role"},
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_role_with_duplicate_name(client):
    headers = await get_auth_headers(client)

    first_response = await create_role(
        client, headers, name=f"first_{uuid.uuid4().hex[:10]}"
    )
    second_response = await create_role(
        client, headers, name=f"second_{uuid.uuid4().hex[:10]}"
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    first_role_name = first_response.json()["name"]
    second_role_id = second_response.json()["id"]

    response = await client.patch(
        f"{BASE_URL}{second_role_id}",
        json={"name": first_role_name},
        headers=headers,
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_update_role_with_empty_payload(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    role_id = create_response.json()["id"]

    response = await client.patch(
        f"{BASE_URL}{role_id}",
        json={},
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_role_with_invalid_name(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    role_id = create_response.json()["id"]

    response = await client.patch(
        f"{BASE_URL}{role_id}",
        json={"name": "A"},
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_role_without_authentication(client):
    response = await client.patch(
        f"{BASE_URL}{uuid.uuid4()}",
        json={"name": "updated_role"},
    )

    assert response.status_code == 401


# --------------------------------------------------
# DELETE ROLE
# DELETE /rbac/roles/{role_id}
# --------------------------------------------------

@pytest.mark.asyncio
async def test_delete_role_success(client):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    role_id = create_response.json()["id"]

    response = await client.delete(
        f"{BASE_URL}{role_id}",
        headers=headers,
    )

    assert response.status_code == 200

    # Confirm that the role is actually deleted.
    get_response = await client.get(
        f"{BASE_URL}{role_id}",
        headers=headers,
    )

    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_role(client):
    headers = await get_auth_headers(client)

    response = await client.delete(
        f"{BASE_URL}{uuid.uuid4()}",
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_role_without_authentication(client):
    response = await client.delete(
        f"{BASE_URL}{uuid.uuid4()}"
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_delete_role_cascades_associations(client, db_session):
    headers = await get_auth_headers(client)

    create_response = await create_role(client, headers)
    assert create_response.status_code == 201

    role_id = uuid.UUID(create_response.json()["id"])

    # Create a user and permission for association records.
    user = User(
        email=f"{uuid.uuid4()}@example.com",
        password_hash="test-password-hash",
    )

    permission = Permission(
        name=f"test_permission_{uuid.uuid4().hex[:10]}"
    )

    db_session.add_all([user, permission])
    await db_session.flush()

    user_role = UserRole(
        user_id=user.id,
        role_id=role_id,
    )

    role_permission = RolePermission(
        role_id=role_id,
        permission_id=permission.id,
    )

    db_session.add_all([user_role, role_permission])
    await db_session.commit()

    # Delete the role through the API.
    response = await client.delete(
        f"{BASE_URL}{role_id}",
        headers=headers,
    )

    assert response.status_code == 200

    # Verify database cascade deletion.
    user_role_count = await db_session.scalar(
        select(func.count())
        .select_from(UserRole)
        .where(UserRole.role_id == role_id)
    )

    role_permission_count = await db_session.scalar(
        select(func.count())
        .select_from(RolePermission)
        .where(RolePermission.role_id == role_id)
    )

    assert user_role_count == 0
    assert role_permission_count == 0


# --------------------------------------------------
# TRANSACTION RECOVERY
# --------------------------------------------------

@pytest.mark.asyncio
async def test_session_works_after_duplicate_role_error(client):
    headers = await get_auth_headers(client)

    role_name = f"duplicate_{uuid.uuid4().hex[:10]}"

    first_response = await create_role(
        client, headers, name=role_name
    )
    assert first_response.status_code == 201

    duplicate_response = await create_role(
        client, headers, name=role_name
    )
    assert duplicate_response.status_code == 409

    # A subsequent database operation should still succeed.
    new_role_response = await create_role(
        client,
        headers,
        name=f"valid_{uuid.uuid4().hex[:10]}",
    )

    assert new_role_response.status_code == 201
