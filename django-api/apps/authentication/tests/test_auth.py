import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

API_KEY = "test-api-key"


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def api_key_headers():
    return {"HTTP_APP_API_KEY": API_KEY}


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="test@example.com",
        username="testuser",
        password="securepassword123",
    )


@pytest.fixture
def auth_client(user):
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return client, refresh


@pytest.mark.django_db
class TestRegister:
    def test_register_success(self, client, api_key_headers, settings):
        settings.APP_API_SECRET_KEY = API_KEY
        url = reverse("auth-register")
        data = {"email": "new@example.com", "username": "newuser", "password": "securepass123"}
        response = client.post(url, data, format="json", **api_key_headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert "access" in response.data
        assert "refresh" in response.data

    def test_register_missing_api_key(self, client):
        url = reverse("auth-register")
        data = {"email": "new@example.com", "username": "newuser", "password": "securepass123"}
        response = client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_register_duplicate_email(self, client, user, api_key_headers, settings):
        settings.APP_API_SECRET_KEY = API_KEY
        url = reverse("auth-register")
        data = {"email": "test@example.com", "username": "other", "password": "securepass123"}
        response = client.post(url, data, format="json", **api_key_headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_short_password(self, client, api_key_headers, settings):
        settings.APP_API_SECRET_KEY = API_KEY
        url = reverse("auth-register")
        data = {"email": "new@example.com", "username": "newuser", "password": "short"}
        response = client.post(url, data, format="json", **api_key_headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogin:
    def test_login_success(self, client, user, api_key_headers, settings):
        settings.APP_API_SECRET_KEY = API_KEY
        url = reverse("auth-login")
        data = {"email": "test@example.com", "password": "securepassword123"}
        response = client.post(url, data, format="json", **api_key_headers)
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_login_wrong_password(self, client, user, api_key_headers, settings):
        settings.APP_API_SECRET_KEY = API_KEY
        url = reverse("auth-login")
        data = {"email": "test@example.com", "password": "wrongpassword"}
        response = client.post(url, data, format="json", **api_key_headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_missing_api_key(self, client, user):
        url = reverse("auth-login")
        data = {"email": "test@example.com", "password": "securepassword123"}
        response = client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestLogout:
    def test_logout_success(self, auth_client):
        client, refresh = auth_client
        url = reverse("auth-logout")
        response = client.post(url, {"refresh": str(refresh)}, format="json")
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_logout_no_token(self, auth_client):
        client, _ = auth_client
        url = reverse("auth-logout")
        response = client.post(url, {}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_logout_requires_auth(self, client):
        url = reverse("auth-logout")
        response = client.post(url, {}, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestDeleteAccount:
    def test_delete_account(self, auth_client, user):
        client, _ = auth_client
        url = reverse("auth-delete-account")
        response = client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not User.objects.filter(pk=user.pk).exists()

    def test_delete_account_requires_auth(self, client):
        url = reverse("auth-delete-account")
        response = client.delete(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
