import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.django_db


def post_json(client, path, body, expected=200):
    response = client.post(path, data=json.dumps(body, ensure_ascii=False), content_type="application/json")
    assert response.status_code == expected, response.content.decode("utf-8", errors="replace")
    return response.json()


def assert_complete_hexagram(payload):
    result = payload["hexagram_result"]
    for key in ["base_hexagram", "changed_hexagram", "mutual_hexagram", "wrong_hexagram", "zong_hexagram"]:
        assert 1 <= result[key]["index"] <= 64
        assert len(result[key]["lines"]) == 6
    assert 1 <= result["moving_line"] <= 6


def assert_clean_json(payload):
    text = json.dumps(payload, ensure_ascii=False)
    for marker in ["\ufffd", "?", "撠", "擃", "嚗", "韏", "蝯", "鞈", "甇"]:
        assert marker not in text


def test_home_page_is_simplified_and_js_has_no_duplicate_helpers(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.content.decode("utf-8")
    assert "1. 請卦" in html
    assert "2. 結果" in html
    assert "3. 解卦建議" in html
    assert "濟公" not in html
    assert "Rule Trace" not in html
    assert "mod1to8" not in html

    workbench_js = (Path(__file__).resolve().parents[1] / "static" / "js" / "workbench.js").read_text(encoding="utf-8")
    assert workbench_js.count("function clearReadingLoading") == 1


def test_full_mvp_api_flow_and_clean_rule_reading(client):
    normalized = {
        "lunar_year_branch": "辰",
        "lunar_year_num": 5,
        "lunar_month_num": 12,
        "lunar_day_num": 17,
        "hour_branch": "申",
        "hour_num": 9,
    }
    created = post_json(
        client,
        "/api/v1/divinations/time",
        {"question": "今日合作是否可行？", "normalized": normalized},
        expected=201,
    )
    assert_complete_hexagram(created)
    assert created["hexagram_result"]["base_hexagram"]["name"] == "澤火革"

    rule = post_json(
        client,
        f"/api/v1/divinations/{created['id']}/interpretations",
        {"engine_type": "rule"},
        expected=201,
    )
    interpretation = rule["interpretation"]["interpretation"]
    assert "summary" in interpretation
    assert interpretation["source_layer_weights"][0]["label"] == "經文層"
    assert interpretation["method_boundary"]["label"] == "梅花時間卦"
    assert interpretation["reading_priority"]["policy"] == "single_moving_line_v1"
    assert interpretation["hexagram_knowledge"]["recommended_actions"]
    assert_clean_json(rule["interpretation"])

    outcome = post_json(
        client,
        f"/api/v1/divinations/{created['id']}/outcomes",
        {"outcome_text": "流程測試：後驗可保存。", "tags": ["flow-test"]},
        expected=201,
    )
    assert outcome["outcome_text"]

    detail = client.get(f"/api/v1/divinations/{created['id']}")
    assert detail.status_code == 200
    assert detail.json()["outcomes"]


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/api/v1/divinations/object", {"question": "物數流程測試", "object_count": 17, "context_count": 6}),
        ("/api/v1/divinations/sound", {"question": "聲音流程測試", "sound_count": 7, "pause_count": 2}),
        ("/api/v1/divinations/text", {"question": "字占流程測試", "text": "合作可行", "stroke_count": 42}),
    ],
)
def test_all_number_methods_complete(path, body, client):
    payload = post_json(client, path, body, expected=201)
    assert_complete_hexagram(payload)


def test_life_and_lost_item_flows_are_readable(client):
    life = post_json(client, "/api/v1/numerology/life-code", {"code": "19950102"})
    assert life["life_number"] == 9
    assert life["archetype"]["title"] == "夢想與服務"
    assert_clean_json(life)

    lost = post_json(
        client,
        "/api/v1/divinations/lost-item",
        {
            "question_text": "耳機不見，想問是否還在家裡？",
            "item_name": "藍牙耳機",
            "theft_suspected": "unspecified",
            "last_seen_context": "客廳桌上",
            "method": "meihua_time",
            "normalized": {
                "lunar_year_branch": "子",
                "lunar_year_num": 1,
                "lunar_month_num": 1,
                "lunar_day_num": 5,
                "hour_branch": "寅",
                "hour_num": 3,
            },
        },
        expected=201,
    )
    assert_complete_hexagram(lost)
    assert lost["method"] == "lost_item"
    assert lost["lost_item_interpretation"]["search_actions"]
    assert_clean_json(lost["lost_item_interpretation"])
