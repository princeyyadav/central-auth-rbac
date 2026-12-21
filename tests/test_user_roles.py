
import uuid

import pytest


BASE_URL = "/rbac/users"
PASSWORD = "StrongPass123!"


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

async def create_user(client):
    """
    Creates a user through the signup endpoint.
    Returns the created user's ID.
    """
    email = f"user_{uuid.uuid4().hex[:10]}@example.com"

    response = await client.post(
        "/auth/signup",
        json={
            "email": email,
            "password": PASSWORD,
        },
    )

    assert response.status_code in (200, 201)

    return response.json()["id"]


async def get_auth_headers(client):
    """
    Creates a user, logs in, and returns authorization headers.
    """
    email = f"auth_{uuid.uuid4().hex[:10]}@example.com"

    signup_response = await client.post(
        "/auth/signup",
        json={
            "email": email,
            "password": PASSWORD,
        },
    )

    assert signup_response.status_code in (200, 201)

    login_response = await client.post(
        "/auth/login",
        json={
            "email": email,
            "password": PASSWORD,
        },
    )

    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {access_token}"
    }


async def create_role(client, headers, name=None):
    """
    Creates a role through the Role API.
    """
    if name is None:
        name = f"test_role_{uuid.uuid4().hex[:10]}"

    response = await client.post(
        "/rbac/roles/",
        headers=headers,
        json={
            "name": name,
            "description": "User role test",
        },
    )

    assert response.status_code == 201

    return response.json()


# ---------------------------------------------------------
# ASSIGN ROLES
# ---------------------------------------------------------

@pytest.mark.asyncio
async def test_assign_roles_success(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role1 = await create_role(client, headers)
    role2 = await create_role(client, headers)

    response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [
                role1["id"],
                role2["id"],
            ]
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["user_id"] == user_id
    assert data["count"] == 2
    assert data["message"] == "Roles assigned to user successfully."

    returned_roles = {
        role["id"]: role["name"]
        for role in data["roles"]
    }

    assert returned_roles == {
        role1["id"]: role1["name"],
        role2["id"]: role2["name"],
    }


@pytest.mark.asyncio
async def test_assign_single_role_success(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role = await create_role(client, headers)

    response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["count"] == 1
    assert data["roles"][0]["id"] == role["id"]
    assert data["roles"][0]["name"] == role["name"]


@pytest.mark.asyncio
async def test_assign_roles_without_authentication(client):
    headers = await get_auth_headers(client)

    user_id = await create_user(client)
    role = await create_role(client, headers)

    response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        json={
            "role_ids": [role["id"]]
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_assign_roles_to_nonexistent_user(client):
    headers = await get_auth_headers(client)
    role = await create_role(client, headers)

    response = await client.post(
        f"{BASE_URL}/{uuid.uuid4()}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_assign_nonexistent_role(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [str(uuid.uuid4())]
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_assign_already_assigned_role(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role = await create_role(client, headers)

    first_response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert first_response.status_code == 201

    second_response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert second_response.status_code == 409


@pytest.mark.asyncio
async def test_assign_roles_with_duplicate_ids_in_request(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role = await create_role(client, headers)

    response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [
                role["id"],
                role["id"],
            ]
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_assign_roles_with_empty_list(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": []
        },
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# GET USER ROLES
# ---------------------------------------------------------

@pytest.mark.asyncio
async def test_get_user_roles_success(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role1 = await create_role(client, headers)
    role2 = await create_role(client, headers)

    assign_response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [
                role1["id"],
                role2["id"],
            ]
        },
    )

    assert assign_response.status_code == 201

    response = await client.get(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    returned_roles = {
        role["id"]: role["name"]
        for role in data["roles"]
    }

    assert returned_roles == {
        role1["id"]: role1["name"],
        role2["id"]: role2["name"],
    }


@pytest.mark.asyncio
async def test_get_user_roles_returns_empty_list(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    response = await client.get(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["roles"] == []


@pytest.mark.asyncio
async def test_get_roles_for_nonexistent_user(client):
    headers = await get_auth_headers(client)

    response = await client.get(
        f"{BASE_URL}/{uuid.uuid4()}/roles/",
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_user_roles_without_authentication(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    response = await client.get(
        f"{BASE_URL}/{user_id}/roles/",
    )

    assert response.status_code == 401


# ---------------------------------------------------------
# REMOVE ROLES
# ---------------------------------------------------------

@pytest.mark.asyncio
async def test_remove_roles_success(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role1 = await create_role(client, headers)
    role2 = await create_role(client, headers)

    assign_response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [
                role1["id"],
                role2["id"],
            ]
        },
    )

    assert assign_response.status_code == 201

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [
                role1["id"],
                role2["id"],
            ]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["user_id"] == user_id
    assert data["count"] == 2
    assert data["message"] == "Roles removed from user successfully."

    returned_roles = {
        role["id"]: role["name"]
        for role in data["roles"]
    }

    assert returned_roles == {
        role1["id"]: role1["name"],
        role2["id"]: role2["name"],
    }

    # Verify that the roles are actually removed.
    get_response = await client.get(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
    )

    assert get_response.status_code == 200
    assert get_response.json()["roles"] == []


@pytest.mark.asyncio
async def test_remove_single_role_success(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role = await create_role(client, headers)

    assign_response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert assign_response.status_code == 201

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 1
    assert data["roles"][0]["id"] == role["id"]
    assert data["roles"][0]["name"] == role["name"]


@pytest.mark.asyncio
async def test_remove_roles_from_nonexistent_user(client):
    headers = await get_auth_headers(client)
    role = await create_role(client, headers)

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{uuid.uuid4()}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_remove_nonexistent_role(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [str(uuid.uuid4())]
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_remove_role_not_assigned_to_user(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role = await create_role(client, headers)

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [role["id"]]
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_remove_roles_with_partial_unassigned_role(client):
    """
    If one requested role is not assigned, none of the roles
    should be removed.
    """
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    assigned_role = await create_role(client, headers)
    unassigned_role = await create_role(client, headers)

    assign_response = await client.post(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [assigned_role["id"]]
        },
    )

    assert assign_response.status_code == 201

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [
                assigned_role["id"],
                unassigned_role["id"],
            ]
        },
    )

    assert response.status_code == 404

    # The assigned role must still exist because the removal
    # operation should be atomic.
    get_response = await client.get(
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
    )

    assert get_response.status_code == 200

    roles = get_response.json()["roles"]

    assert len(roles) == 1
    assert roles[0]["id"] == assigned_role["id"]


@pytest.mark.asyncio
async def test_remove_roles_with_duplicate_ids_in_request(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    role = await create_role(client, headers)

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": [
                role["id"],
                role["id"],
            ]
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_remove_roles_with_empty_list(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        headers=headers,
        json={
            "role_ids": []
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_remove_roles_without_authentication(client):
    headers = await get_auth_headers(client)
    user_id = await create_user(client)
    role = await create_role(client, headers)

    response = await client.request(
        "DELETE",
        f"{BASE_URL}/{user_id}/roles/",
        json={
            "role_ids": [role["id"]]
        },
    )

    assert response.status_code == 401
