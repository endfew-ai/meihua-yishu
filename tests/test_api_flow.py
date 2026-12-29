import json

import pytest
from django.core.management import call_command

pytestmark = pytest.mark.django_db


def test_health_and_calendar_normalize_endpoints(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["ok"] is True

    normalized = client.post(
        "/api/v1/calendar/normalize",
        data=json.dumps({"timestamp": "2026-05-11T22:30:00+08:00", "tzid": "Asia/Taipei"}),
        content_type="application/json",
    )
    assert normalized.status_code == 200
    assert "derived_chronology" in normalized.json()


def test_time_divination_api_accepts_normalized_input(client):
    response = client.post(
        "/api/v1/divinations/time",
        data=json.dumps(
            {
                "question": "觀梅占測試",
                "normalized": {
                    "lunar_year_branch": "辰",
                    "lunar_year_num": 5,
                    "lunar_month_num": 12,
                    "lunar_day_num": 17,
                    "hour_branch": "申",
                    "hour_num": 9,
                },
            }
        ),
        content_type="application/json",
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["hexagram_result"]["base_hexagram"]["name"] == "澤火革"
    detail = client.get(f"/api/v1/divinations/{payload['id']}")
    assert detail.status_code == 200


def test_ai_failure_or_disabled_does_not_block_interpretation(client):
    created = client.post(
        "/api/v1/divinations/time",
        data=json.dumps(
            {
                "normalized": {
                    "lunar_year_branch": "辰",
                    "lunar_year_num": 5,
                    "lunar_month_num": 12,
                    "lunar_day_num": 17,
                    "hour_branch": "申",
                    "hour_num": 9,
                }
            }
        ),
        content_type="application/json",
    ).json()
    response = client.post(
        f"/api/v1/divinations/{created['id']}/interpretations",
        data=json.dumps({"engine_type": "ollama"}),
        content_type="application/json",
    )
    assert response.status_code == 201
    assert "interpretation" in response.json()


def test_rule_interpretation_returns_professional_structure(client):
    created = client.post(
        "/api/v1/divinations/time",
        data=json.dumps(
            {
                "question": "合作是否可行",
                "normalized": {
                    "lunar_year_branch": "辰",
                    "lunar_year_num": 5,
                    "lunar_month_num": 12,
                    "lunar_day_num": 17,
                    "hour_branch": "申",
                    "hour_num": 9,
                },
            }
        ),
        content_type="application/json",
    ).json()
    response = client.post(
        f"/api/v1/divinations/{created['id']}/interpretations",
        data=json.dumps({"engine_type": "rule"}),
        content_type="application/json",
    )
    assert response.status_code == 201
    interpretation = response.json()["interpretation"]
    assert interpretation["facts"]["base_hexagram"] == "澤火革"
    assert "body_use_assessment" in interpretation["interpretation"]
    assert interpretation["interpretation"]["source_layer_weights"][0]["label"] == "經文層"
    assert interpretation["interpretation"]["method_boundary"]["label"] == "梅花時間卦"
    assert interpretation["interpretation"]["reading_priority"]["policy"] == "single_moving_line_v1"
    assert interpretation["interpretation"]["reading_priority"]["label"] == "一爻動讀法"


def test_repeated_question_reduces_interpretation_confidence(client):
    body = {
        "question": "同一件事是否可成",
        "normalized": {
            "lunar_year_branch": "辰",
            "lunar_year_num": 5,
            "lunar_month_num": 12,
            "lunar_day_num": 17,
            "hour_branch": "申",
            "hour_num": 9,
        },
    }
    first = client.post(
        "/api/v1/divinations/time",
        data=json.dumps(body),
        content_type="application/json",
    )
    assert first.status_code == 201
    second = client.post(
        "/api/v1/divinations/time",
        data=json.dumps(body),
        content_type="application/json",
    ).json()
    response = client.post(
        f"/api/v1/divinations/{second['id']}/interpretations",
        data=json.dumps({"engine_type": "rule"}),
        content_type="application/json",
    )
    assert response.status_code == 201
    interpretation = response.json()["interpretation"]
    confidence = interpretation["interpretation"]["confidence"]
    assert confidence["level"] == "reduced"
    assert confidence["repeated_question_count_before_this_session"] == 1
    assert any("再三瀆" in warning for warning in confidence["warnings"])


def test_ai_status_endpoint(client):
    response = client.get("/api/v1/ai/status")
    assert response.status_code == 200
    assert response.json()["provider"] == "ollama"


def test_hexagram_api_and_seed_commands(client):
    call_command("seed_hexagrams")
    call_command("seed_interpretation_data")
    response = client.get("/api/v1/hexagrams/49")
    assert response.status_code == 200
    payload = response.json()
    profile = payload["knowledge_profile"]
    assert profile["gist_summary"] == "改革變制，須得時、得信、得正。"
    assert "先取信再變制" in profile["recommended_actions"]
    assert profile["chapter_group"] == "下經"
    assert len(payload["line_texts"]) == 6
    assert payload["commentaries"]


@pytest.mark.parametrize(
    ("endpoint", "body"),
    [
        ("/api/v1/divinations/object", {"question": "物數測試", "object_count": 17, "context_count": 6}),
        ("/api/v1/divinations/sound", {"question": "聲音測試", "sound_count": 7, "pause_count": 2}),
        ("/api/v1/divinations/text", {"question": "字占測試", "text": "合作可成", "stroke_count": 42}),
    ],
)
def test_number_divination_methods_create_complete_hexagram_set(client, endpoint, body):
    response = client.post(
        endpoint,
        data=json.dumps(body),
        content_type="application/json",
    )
    assert response.status_code == 201
    payload = response.json()
    result = payload["hexagram_result"]
    assert result["base_hexagram"]["index"] in range(1, 65)
    assert result["changed_hexagram"]["index"] in range(1, 65)
