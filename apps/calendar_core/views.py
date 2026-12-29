import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from apps.calendar_core.services import CalendarPolicy, normalize_civil_time


def read_json(request):
    if not request.body:
        return {}
    return json.loads(request.body.decode("utf-8"))


@csrf_exempt
@require_http_methods(["POST"])
def normalize_time(request):
    try:
        body = read_json(request)
        policy = CalendarPolicy(
            calendar_mode=body.get("calendar_mode", "lunar"),
            year_boundary_mode=body.get("year_boundary_mode", "lunar_new_year"),
            month_mode=body.get("month_mode", "lunar_month_number"),
            hour_mode=body.get("hour_mode", "branch_23_to_01"),
            day_boundary_mode=body.get("day_boundary_mode", "civil_midnight"),
            leap_second_policy=body.get("leap_second_policy", "reject"),
        )
        payload = normalize_civil_time(
            body["timestamp"],
            body.get("tzid", "Asia/Taipei"),
            fold=int(body.get("fold", 0)),
            policy=policy,
        )
    except (KeyError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        return JsonResponse({"error": "BAD_REQUEST", "message": str(exc)}, status=400)
    return JsonResponse(payload)

