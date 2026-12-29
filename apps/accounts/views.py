import json
import uuid

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from apps.accounts.models import ApiKey


def read_json(request):
    if not request.body:
        return {}
    return json.loads(request.body.decode("utf-8"))


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def create_api_key(request):
    body = read_json(request)
    api_key, raw = ApiKey.issue(
        user=request.user,
        name=body.get("name", "API key"),
        scopes=body.get("scopes", []),
        expires_at=None,
    )
    return JsonResponse(
        {
            "id": str(api_key.id),
            "name": api_key.name,
            "key_prefix": api_key.key_prefix,
            "secret": raw,
            "created_at": api_key.created_at.isoformat(),
        },
        status=201,
    )


@csrf_exempt
@login_required
@require_http_methods(["DELETE"])
def delete_api_key(request, key_id: uuid.UUID):
    updated = ApiKey.objects.filter(id=key_id, user=request.user, revoked_at__isnull=True).update(
        revoked_at=timezone.now()
    )
    if not updated:
        return JsonResponse({"error": "NOT_FOUND"}, status=404)
    return JsonResponse({"ok": True})

