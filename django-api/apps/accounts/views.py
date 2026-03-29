import hashlib
import secrets
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AccountToken
from .serializers import (
    AccountDeleteConfirmSerializer,
    AccountDeleteRequestSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
)

User = get_user_model()

TOKEN_EXPIRY_HOURS = 1


def _generate_token():
    raw = secrets.token_urlsafe(32)
    hashed = hashlib.sha256(raw.encode()).hexdigest()
    return raw, hashed


def _get_valid_token(token_str, purpose):
    token_hash = hashlib.sha256(token_str.encode()).hexdigest()
    try:
        return AccountToken.objects.get(
            token_hash=token_hash,
            purpose=purpose,
            used=False,
            expires_at__gt=timezone.now(),
        )
    except AccountToken.DoesNotExist:
        return None


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        # Always return the same message to avoid leaking whether email exists
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"message": "If that email is registered, a reset link has been sent."})

        raw_token, token_hash = _generate_token()
        AccountToken.objects.create(
            user=user,
            purpose=AccountToken.PURPOSE_PASSWORD_RESET,
            token_hash=token_hash,
            expires_at=timezone.now() + timedelta(hours=TOKEN_EXPIRY_HOURS),
        )

        html_body = render_to_string("email/password_reset.html", {"token": raw_token, "user": user})
        send_mail(
            subject="Password Reset Request",
            message=f"Your password reset token: {raw_token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            html_message=html_body,
            fail_silently=True,
        )

        return Response({"message": "If that email is registered, a reset link has been sent."})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token_obj = _get_valid_token(
            serializer.validated_data["token"], AccountToken.PURPOSE_PASSWORD_RESET
        )
        if not token_obj:
            return Response(
                {"error": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST
            )

        token_obj.user.set_password(serializer.validated_data["new_password"])
        token_obj.user.save()
        token_obj.used = True
        token_obj.save()

        return Response({"message": "Password reset successful."})


class AccountDeleteRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AccountDeleteRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"message": "If that email is registered, a confirmation link has been sent."})

        raw_token, token_hash = _generate_token()
        AccountToken.objects.create(
            user=user,
            purpose=AccountToken.PURPOSE_ACCOUNT_DELETION,
            token_hash=token_hash,
            expires_at=timezone.now() + timedelta(hours=TOKEN_EXPIRY_HOURS),
        )

        html_body = render_to_string(
            "email/account_deletion.html", {"token": raw_token, "user": user}
        )
        send_mail(
            subject="Account Deletion Confirmation",
            message=f"Your account deletion token: {raw_token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            html_message=html_body,
            fail_silently=True,
        )

        return Response({"message": "If that email is registered, a confirmation link has been sent."})


class AccountDeleteConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AccountDeleteConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token_obj = _get_valid_token(
            serializer.validated_data["token"], AccountToken.PURPOSE_ACCOUNT_DELETION
        )
        if not token_obj:
            return Response(
                {"error": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST
            )

        token_obj.used = True
        token_obj.save()
        token_obj.user.delete()

        return Response({"message": "Account deleted successfully."})
