import json

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from apps.accounts.auth import user_from_request
from apps.calendar_core.services import CalendarPolicy, normalize_civil_time
from apps.divinations.models import (
    CaseOutcome,
    DerivedChronology,
    DivinationSession,
    HexagramResult,
    NormalizedTimeInput,
)
from apps.hexagrams.engine import calculate_number_hexagram, calculate_time_hexagram
from apps.interpretations.models import InterpretationRun
from apps.interpretations.services import build_rule_interpretation, generate_ai_interpretation
from apps.knowledge.life_numbers import calculate_life_number
from apps.knowledge.lost_item import LOST_ITEM_ALGORITHM_VERSION, analyze_lost_item


def read_json(request):
    if not request.body:
        return {}
    return json.loads(request.body.decode("utf-8"))


def health(request):
    return JsonResponse({"ok": True, "app": "meihua-yishu"})


def workbench(request):
    return render(request, "workbench.html")


def session_to_payload(session: DivinationSession) -> dict:
    result = session.hexagram_result.result_json
    normalized_time = getattr(session, "normalized_time", None)
    derived_chronology = getattr(session, "derived_chronology", None)
    return {
        "id": str(session.id),
        "method": session.method,
        "question": session.question,
        "source_event": session.source_event,
        "algorithm_version": session.algorithm_version,
        "created_at": session.created_at.isoformat(),
        "normalized_time_input": {
            "ts_local": normalized_time.ts_local,
            "ts_utc": normalized_time.ts_utc,
            "tzid": normalized_time.tzid,
            "fold": normalized_time.fold,
            "calendar_mode": normalized_time.calendar_mode,
            "year_boundary_mode": normalized_time.year_boundary_mode,
            "month_mode": normalized_time.month_mode,
            "hour_mode": normalized_time.hour_mode,
            "day_boundary_mode": normalized_time.day_boundary_mode,
            "leap_second_policy": normalized_time.leap_second_policy,
            "tzdb_version": normalized_time.tzdb_version,
        }
        if normalized_time
        else None,
        "derived_chronology": {
            "lunar_year": derived_chronology.lunar_year,
            "lunar_year_branch": derived_chronology.lunar_year_branch,
            "lunar_year_num": derived_chronology.lunar_year_num,
            "lunar_month_num": derived_chronology.lunar_month_num,
            "lunar_day_num": derived_chronology.lunar_day_num,
            "is_leap_month": derived_chronology.is_leap_month,
            "hour_branch": derived_chronology.hour_branch,
            "hour_num": derived_chronology.hour_num,
        }
        if derived_chronology
        else None,
        "hexagram_result": result,
        "interpretations": [
            {
                "id": str(item.id),
                "engine_type": item.engine_type,
                "model_name": item.model_name,
                "prompt_version": item.prompt_version,
                "structured_output_json": item.structured_output_json,
                "latency_ms": item.latency_ms,
                "error": item.error,
                "created_at": item.created_at.isoformat(),
            }
            for item in session.interpretation_runs.all()
        ],
        "outcomes": [
            {
                "id": item.id,
                "happened_at": item.happened_at.isoformat() if item.happened_at else None,
                "outcome_text": item.outcome_text,
                "verified_by": item.verified_by,
                "tags": item.tags,
                "created_at": item.created_at.isoformat(),
            }
            for item in session.outcomes.all()
        ],
    }


def authorize_session(request, session: DivinationSession) -> bool:
    actor = user_from_request(request)
    if session.user_id is None:
        return True
    return bool(actor and actor.id == session.user_id)


def chronology_from_body(body):
    if "normalized" in body:
        normalized = body["normalized"]
        return {
            "time_input": {
                "ts_local": normalized.get("ts_local", ""),
                "ts_utc": normalized.get("ts_utc", ""),
                "tzid": normalized.get("tzid", "manual"),
                "fold": int(normalized.get("fold", 0)),
                "calendar_mode": normalized.get("calendar_mode", "normalized"),
                "year_boundary_mode": normalized.get("year_boundary_mode", "manual"),
                "month_mode": normalized.get("month_mode", "manual"),
                "hour_mode": normalized.get("hour_mode", "manual"),
                "day_boundary_mode": normalized.get("day_boundary_mode", "manual"),
                "leap_second_policy": normalized.get("leap_second_policy", "reject"),
                "tzdb_version": normalized.get("tzdb_version", "manual"),
            },
            "derived": {
                "lunar_year": normalized.get("lunar_year"),
                "lunar_year_branch": normalized["lunar_year_branch"],
                "lunar_year_num": int(normalized["lunar_year_num"]),
                "lunar_month_num": int(normalized["lunar_month_num"]),
                "lunar_day_num": int(normalized["lunar_day_num"]),
                "is_leap_month": bool(normalized.get("is_leap_month", False)),
                "hour_branch": normalized["hour_branch"],
                "hour_num": int(normalized["hour_num"]),
            },
            "trace": ["manual normalized input accepted"],
        }

    policy = CalendarPolicy(
        calendar_mode=body.get("calendar_mode", "lunar"),
        year_boundary_mode=body.get("year_boundary_mode", "lunar_new_year"),
        month_mode=body.get("month_mode", "lunar_month_number"),
        hour_mode=body.get("hour_mode", "branch_23_to_01"),
        day_boundary_mode=body.get("day_boundary_mode", "civil_midnight"),
        leap_second_policy=body.get("leap_second_policy", "reject"),
    )
    normalized = normalize_civil_time(
        body["timestamp"],
        body.get("tzid", "Asia/Taipei"),
        fold=int(body.get("fold", 0)),
        policy=policy,
    )
    return {
        "time_input": {k: normalized[k] for k in normalized if k not in {"derived_chronology", "rule_trace"}},
        "derived": normalized["derived_chronology"],
        "trace": normalized["rule_trace"],
    }


def optional_chronology_from_body(body):
    if "normalized" in body or body.get("timestamp"):
        return chronology_from_body(body)
    return None


def create_hexagram_result_record(session, result, rule_trace_prefix=None):
    HexagramResult.objects.create(
        session=session,
        upper_num=result["upper_trigram_num"],
        lower_num=result["lower_trigram_num"],
        moving_line=result["moving_line"],
        base_hex_idx=result["base_hexagram"]["index"],
        changed_hex_idx=result["changed_hexagram"]["index"],
        mutual_hex_idx=result["mutual_hexagram"]["index"],
        wrong_hex_idx=result["wrong_hexagram"]["index"],
        zong_hex_idx=result["zong_hexagram"]["index"],
        upper_mutual_num=result["mutual_pair"]["upper_num"],
        lower_mutual_num=result["mutual_pair"]["lower_num"],
        special_mutual_rule_applied=result["mutual_pair"]["special_rule_applied"],
        body_trigram=result["body_use"]["body_trigram"],
        use_trigram=result["body_use"]["use_trigram"],
        body_use_policy=result["body_use"]["policy"],
        result_json=result,
        rule_trace=(rule_trace_prefix or []) + result["rule_trace"],
    )


def positive_int(body, key, *, default=None):
    value = body.get(key, default)
    if value in {None, ""}:
        if default is None:
            raise ValueError(f"{key} is required")
        value = default
    value = int(value)
    if value <= 0:
        raise ValueError(f"{key} must be positive")
    return value


@csrf_exempt
@require_http_methods(["POST"])
def create_time_divination(request):
    try:
        body = read_json(request)
        chronology = chronology_from_body(body)
        derived = chronology["derived"]
        result = calculate_time_hexagram(
            int(derived["lunar_year_num"]),
            int(derived["lunar_month_num"]),
            int(derived["lunar_day_num"]),
            int(derived["hour_num"]),
        )
        actor = user_from_request(request)
        with transaction.atomic():
            session = DivinationSession.objects.create(
                user=actor,
                method="time",
                question=body.get("question", ""),
                source_event=body.get("source_event", {}),
                algorithm_version=result["algorithm_version"],
            )
            NormalizedTimeInput.objects.create(session=session, **chronology["time_input"])
            DerivedChronology.objects.create(session=session, **derived)
            create_hexagram_result_record(session, result, chronology["trace"])
    except (KeyError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        return JsonResponse({"error": "BAD_REQUEST", "message": str(exc)}, status=400)
    return JsonResponse(session_to_payload(session), status=201)


def method_result_from_body(method, body):
    chronology = optional_chronology_from_body(body)
    hour_seed = chronology["derived"]["hour_num"] if chronology else 1
    if method == "object":
        object_count = positive_int(body, "object_count")
        context_count = positive_int(body, "context_count", default=hour_seed)
        moving_count = positive_int(body, "moving_count", default=object_count + context_count)
        result = calculate_number_hexagram(
            object_count,
            object_count + context_count,
            object_count + context_count + moving_count,
            method_label="object_count",
        )
    elif method == "sound":
        sound_count = positive_int(body, "sound_count")
        pause_count = positive_int(body, "pause_count", default=hour_seed)
        moving_count = positive_int(body, "moving_count", default=sound_count + pause_count)
        result = calculate_number_hexagram(
            sound_count,
            sound_count + pause_count,
            sound_count + pause_count + moving_count,
            method_label="sound_count",
        )
    elif method == "text":
        text = str(body.get("text", "")).strip()
        if not text:
            raise ValueError("text is required")
        char_count = sum(1 for char in text if not char.isspace())
        stroke_count = positive_int(body, "stroke_count", default=char_count + hour_seed)
        moving_count = positive_int(body, "moving_count", default=char_count + stroke_count)
        result = calculate_number_hexagram(
            char_count,
            stroke_count,
            moving_count,
            method_label="text_count",
        )
    else:
        raise ValueError("unknown method")
    return chronology, result


@csrf_exempt
@require_http_methods(["POST"])
def create_number_divination(request, method):
    if method not in {"object", "sound", "text"}:
        return JsonResponse({"error": "NOT_FOUND"}, status=404)
    try:
        body = read_json(request)
        chronology, result = method_result_from_body(method, body)
        actor = user_from_request(request)
        with transaction.atomic():
            session = DivinationSession.objects.create(
                user=actor,
                method=method,
                question=body.get("question", ""),
                source_event={
                    "method": method,
                    "input": body,
                    "policy": "upper/lower/moving seeds are preserved in result.input_numbers",
                },
                algorithm_version=result["algorithm_version"],
            )
            trace_prefix = []
            if chronology:
                NormalizedTimeInput.objects.create(session=session, **chronology["time_input"])
                DerivedChronology.objects.create(session=session, **chronology["derived"])
                trace_prefix = chronology["trace"]
            create_hexagram_result_record(session, result, trace_prefix)
    except (KeyError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        return JsonResponse({"error": "BAD_REQUEST", "message": str(exc)}, status=400)
    return JsonResponse(session_to_payload(session), status=201)


@csrf_exempt
@require_http_methods(["POST"])
def create_lost_item_divination(request):
    try:
        body = read_json(request)
        method = body.get("method", "meihua_time")
        item_name = str(body.get("item_name", "")).strip()
        theft_suspected = body.get("theft_suspected", "unspecified")
        last_seen_context = str(body.get("last_seen_context", ""))
        chronology = (
            chronology_from_body(body)
            if method == "meihua_time"
            else optional_chronology_from_body(body)
        )
        numbers = [int(x) for x in (body.get("numbers") or [])]
        result = analyze_lost_item(
            item_name=item_name,
            method=method,
            numbers=numbers,
            chronology=chronology["derived"] if chronology else None,
            last_seen_context=last_seen_context,
            theft_suspected=theft_suspected,
        )
        trace_prefix = chronology["trace"] if chronology else []
        actor = user_from_request(request)
        with transaction.atomic():
            session = DivinationSession.objects.create(
                user=actor,
                method="lost_item",
                question=body.get("question_text") or body.get("question", ""),
                source_event={
                    "question_type": "lost_item",
                    "item_name": item_name,
                    "theft_suspected": theft_suspected,
                    "last_seen_context": last_seen_context,
                    "method": method,
                    "input": body,
                },
                algorithm_version=LOST_ITEM_ALGORITHM_VERSION,
            )
            if chronology:
                NormalizedTimeInput.objects.create(session=session, **chronology["time_input"])
                DerivedChronology.objects.create(session=session, **chronology["derived"])
            create_hexagram_result_record(session, result, trace_prefix)
    except (KeyError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        return JsonResponse({"error": "BAD_REQUEST", "message": str(exc)}, status=400)
    payload = session_to_payload(session)
    payload["lost_item_interpretation"] = result["lost_item_interpretation"]
    return JsonResponse(payload, status=201)


@csrf_exempt
@require_http_methods(["POST"])
def analyze_life_number(request):
    try:
        body = read_json(request)
        result = calculate_life_number(body.get("code", ""))
    except (ValueError, json.JSONDecodeError) as exc:
        return JsonResponse({"error": "BAD_REQUEST", "message": str(exc)}, status=400)
    return JsonResponse(result)


@require_http_methods(["GET"])
def get_divination(request, session_id):
    try:
        session = (
            DivinationSession.objects.select_related(
                "normalized_time", "derived_chronology", "hexagram_result"
            )
            .prefetch_related("interpretation_runs", "outcomes")
            .get(id=session_id)
        )
    except DivinationSession.DoesNotExist:
        return JsonResponse({"error": "NOT_FOUND"}, status=404)
    if not authorize_session(request, session):
        return JsonResponse({"error": "FORBIDDEN"}, status=403)
    return JsonResponse(session_to_payload(session))


@csrf_exempt
@require_http_methods(["POST"])
def create_interpretation(request, session_id):
    try:
        session = DivinationSession.objects.select_related("hexagram_result").get(id=session_id)
    except DivinationSession.DoesNotExist:
        return JsonResponse({"error": "NOT_FOUND"}, status=404)
    if not authorize_session(request, session):
        return JsonResponse({"error": "FORBIDDEN"}, status=403)

    body = read_json(request)
    engine_type = body.get("engine_type", "manual")
    if engine_type == "rule":
        structured = build_rule_interpretation(session)
        run = InterpretationRun.objects.create(
            session=session,
            engine_type="rule",
            model_name="deterministic",
            prompt_version="mhys-rule-v1",
            structured_output_json=structured,
        )
    elif engine_type == "manual":
        structured = body.get("structured_output_json") or {
            "facts": session.hexagram_result.result_json,
            "rule_trace": session.hexagram_result.rule_trace,
            "scripture_evidence": body.get("scripture_evidence", []),
            "interpretation": body.get("interpretation", ""),
            "alternatives": body.get("alternatives", []),
            "uncertainties": body.get("uncertainties", []),
        }
        run = InterpretationRun.objects.create(
            session=session,
            engine_type="manual",
            model_name="",
            prompt_version=body.get("prompt_version", "manual-v1"),
            structured_output_json=structured,
        )
    else:
        provider_name = engine_type if engine_type in {"ollama", "openai_compatible"} else None
        engine_type, model_name, structured, latency_ms, error = generate_ai_interpretation(
            session,
            model_name=body.get("model_name") or None,
            profile=body.get("profile", "humanized"),
            provider_name=provider_name,
        )
        run = InterpretationRun.objects.create(
            session=session,
            engine_type=engine_type,
            model_name=model_name,
            prompt_version="mhys-interpret-v1",
            structured_output_json=structured,
            latency_ms=latency_ms,
            error=error,
        )
    return JsonResponse({"interpretation": run.structured_output_json, "id": str(run.id)}, status=201)


@csrf_exempt
@require_http_methods(["POST"])
def create_outcome(request, session_id):
    try:
        session = DivinationSession.objects.get(id=session_id)
    except DivinationSession.DoesNotExist:
        return JsonResponse({"error": "NOT_FOUND"}, status=404)
    if not authorize_session(request, session):
        return JsonResponse({"error": "FORBIDDEN"}, status=403)
    body = read_json(request)
    outcome = CaseOutcome.objects.create(
        session=session,
        happened_at=parse_datetime(body["happened_at"]) if body.get("happened_at") else None,
        outcome_text=body.get("outcome_text", ""),
        verified_by=body.get("verified_by", ""),
        tags=body.get("tags", []),
    )
    return JsonResponse(
        {
            "id": outcome.id,
            "outcome_text": outcome.outcome_text,
            "tags": outcome.tags,
            "created_at": outcome.created_at.isoformat(),
        },
        status=201,
    )
