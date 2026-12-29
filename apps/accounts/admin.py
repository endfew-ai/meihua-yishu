from django.contrib import admin

from apps.accounts.models import ApiKey


@admin.register(ApiKey)
class ApiKeyAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "key_prefix", "expires_at", "revoked_at", "created_at")
    search_fields = ("name", "key_prefix", "user__username", "user__email")
    list_filter = ("revoked_at", "created_at")
    readonly_fields = ("hashed_secret", "key_prefix", "created_at")

