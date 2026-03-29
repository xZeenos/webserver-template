from django.urls import path

from .views import (
    AccountDeleteConfirmView,
    AccountDeleteRequestView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
)

urlpatterns = [
    path("password-reset/request/", PasswordResetRequestView.as_view(), name="password-reset-request"),
    path("password-reset/confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
    path("delete/request/", AccountDeleteRequestView.as_view(), name="account-delete-request"),
    path("delete/confirm/", AccountDeleteConfirmView.as_view(), name="account-delete-confirm"),
]
