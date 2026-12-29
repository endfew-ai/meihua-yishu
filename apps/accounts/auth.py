from __future__ import annotations

from apps.accounts.models import ApiKey


def user_from_request(request):
    if request.user.is_authenticated:
        return request.user

    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    raw = header.removeprefix("Bearer ").strip()
    prefix = raw[:14]
    for api_key in ApiKey.objects.filter(key_prefix=prefix, revoked_at__isnull=True):
        if api_key.is_active() and api_key.hashed_secret == ApiKey.hash_secret(raw):
            return api_key.user
    return None

