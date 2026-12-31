import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from backend.accounts.models import User


@pytest.mark.django_db
def test_user_can_register_without_choosing_a_role():
    client = APIClient()
    response = client.post(
        "/api/auth/register/",
        {
            "username": "newemployee",
            "email": "employee@example.com",
            "first_name": "New",
            "last_name": "Employee",
            "password": "A-Strong-Passphrase-2026!",
            "role": "ADMIN",
        },
        format="json",
    )

    assert response.status_code == 201
    user = User.objects.get(username="newemployee")
    assert user.role == User.Role.EMPLOYEE
    assert "password" not in response.data


@pytest.mark.django_db
def test_registration_rejects_weak_password():
    response = APIClient().post(
        "/api/auth/register/",
        {
            "username": "weakpassword",
            "email": "weak@example.com",
            "password": "123",
        },
        format="json",
    )

    assert response.status_code == 400
    assert "password" in response.data


@pytest.mark.django_db
def test_user_can_login_and_receive_jwt_pair():
    User.objects.create_user(
        username="loginuser",
        email="login@example.com",
        password="A-Strong-Passphrase-2026!",
    )

    response = APIClient().post(
        "/api/auth/token/",
        {
            "username": "loginuser",
            "password": "A-Strong-Passphrase-2026!",
        },
        format="json",
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_refresh_token_returns_new_access_token():
    user = User.objects.create_user(
        username="refreshuser",
        password="A-Strong-Passphrase-2026!",
    )
    refresh_token = str(RefreshToken.for_user(user))

    response = APIClient().post(
        "/api/auth/token/refresh/",
        {"refresh": refresh_token},
        format="json",
    )

    assert response.status_code == 200
    assert "access" in response.data


@pytest.mark.django_db
def test_current_user_endpoint_requires_authentication():
    response = APIClient().get("/api/auth/me/")

    assert response.status_code == 401


@pytest.mark.django_db
def test_authenticated_user_can_read_own_profile():
    user = User.objects.create_user(
        username="profileuser",
        email="profile@example.com",
        password="A-Strong-Passphrase-2026!",
    )
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get("/api/auth/me/")

    assert response.status_code == 200
    assert response.data["username"] == "profileuser"
    assert response.data["role"] == User.Role.EMPLOYEE


@pytest.mark.django_db
def test_user_cannot_change_own_role_or_username():
    user = User.objects.create_user(
        username="safeuser",
        password="A-Strong-Passphrase-2026!",
    )
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.patch(
        "/api/auth/me/",
        {"role": "ADMIN", "username": "newadmin"},
        format="json",
    )

    assert response.status_code == 200
    user.refresh_from_db()
    assert user.role == User.Role.EMPLOYEE
    assert user.username == "safeuser"


@pytest.mark.django_db
def test_logout_blacklists_the_refresh_token():
    user = User.objects.create_user(
        username="logoutuser",
        password="A-Strong-Passphrase-2026!",
    )
    client = APIClient()
    client.force_authenticate(user=user)
    refresh_token = str(RefreshToken.for_user(user))

    response = client.post(
        "/api/auth/logout/",
        {"refresh": refresh_token},
        format="json",
    )

    assert response.status_code == 205
    refresh_response = APIClient().post(
        "/api/auth/token/refresh/",
        {"refresh": refresh_token},
        format="json",
    )
    assert refresh_response.status_code == 401


@pytest.mark.django_db
def test_login_jwt_contains_role_claim():
    user = User.objects.create_user(
        username="claimuser",
        password="A-Strong-Passphrase-2026!",
        role=User.Role.MANAGER,
    )
    response = APIClient().post(
        "/api/auth/token/",
        {"username": user.username, "password": "A-Strong-Passphrase-2026!"},
        format="json",
    )
    token = RefreshToken(response.data["refresh"])
    assert token["role"] == User.Role.MANAGER
    assert token["username"] == user.username
