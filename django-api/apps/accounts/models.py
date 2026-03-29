from django.conf import settings
from django.db import models
from django.utils import timezone


class AccountToken(models.Model):
    PURPOSE_PASSWORD_RESET = "password_reset"
    PURPOSE_ACCOUNT_DELETION = "account_deletion"
    PURPOSE_CHOICES = [
        (PURPOSE_PASSWORD_RESET, "Password Reset"),
        (PURPOSE_ACCOUNT_DELETION, "Account Deletion"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account_tokens",
    )
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES)
    token_hash = models.CharField(max_length=128)  # SHA-256 of raw token
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)

    class Meta:
        db_table = "account_tokens"
        indexes = [
            models.Index(fields=["token_hash", "purpose"]),
        ]

    @property
    def is_valid(self):
        return not self.used and self.expires_at > timezone.now()
