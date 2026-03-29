import hashlib
from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import AccountToken

User = get_user_model()


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="user@example.com",
        username="testuser",
        password="securepassword123",
    )


def _make_token(user, purpose, expired=False, used=False):
    import secrets
    raw = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw.encode()).hexdigest()
    expires = timezone.now() + (timedelta(hours=-1) if expired else timedelta(hours=1))
    AccountToken.objects.create(
        user=user,
        purpose=purpose,
        token_hash=token_hash,
        expires_at=expires,
        used=used,
    )
    return raw


@pytest.mark.django_db
class TestPasswordReset:
    def test_request_sends_email(self, client, user):
        url = reverse("password-reset-request")
        response = client.post(url, {"email": user.email}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert len(mail.outbox) == 1

    def test_request_nonexistent_email(self, client, db):
        url = reverse("password-reset-request")
        response = client.post(url, {"email": "nobody@example.com"}, format="json")
        # Must not reveal whether email exists
        assert response.status_code == status.HTTP_200_OK
        assert len(mail.outbox) == 0

    def test_confirm_success(self, client, user):
        raw_token = _make_token(user, AccountToken.PURPOSE_PASSWORD_RESET)
        url = reverse("password-reset-confirm")
        response = client.post(url, {"token": raw_token, "new_password": "newpassword123"}, format="json")
        assert response.status_code == status.HTTP_200_OK
        user.refresh_from_db()
        assert user.check_password("newpassword123")

    def test_confirm_expired_token(self, client, user):
        raw_token = _make_token(user, AccountToken.PURPOSE_PASSWORD_RESET, expired=True)
        url = reverse("password-reset-confirm")
        response = client.post(url, {"token": raw_token, "new_password": "newpassword123"}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_confirm_invalid_token(self, client, user):
        url = reverse("password-reset-confirm")
        response = client.post(url, {"token": "invalid", "new_password": "newpassword123"}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_confirm_used_token(self, client, user):
        raw_token = _make_token(user, AccountToken.PURPOSE_PASSWORD_RESET, used=True)
        url = reverse("password-reset-confirm")
        response = client.post(url, {"token": raw_token, "new_password": "newpassword123"}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestAccountDeletion:
    def test_request_sends_email(self, client, user):
        url = reverse("account-delete-request")
        response = client.post(url, {"email": user.email}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert len(mail.outbox) == 1

    def test_confirm_deletes_user(self, client, user):
        raw_token = _make_token(user, AccountToken.PURPOSE_ACCOUNT_DELETION)
        url = reverse("account-delete-confirm")
        response = client.post(url, {"token": raw_token}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert not User.objects.filter(pk=user.pk).exists()

    def test_confirm_invalid_token(self, client, db):
        url = reverse("account-delete-confirm")
        response = client.post(url, {"token": "invalid"}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
