from django.contrib import admin

from .models import AccountToken


@admin.register(AccountToken)
class AccountTokenAdmin(admin.ModelAdmin):
    list_display = ["user", "purpose", "created_at", "expires_at", "used"]
    list_filter = ["purpose", "used"]
    search_fields = ["user__email"]
    ordering = ["-created_at"]
    readonly_fields = ["token_hash", "created_at"]
