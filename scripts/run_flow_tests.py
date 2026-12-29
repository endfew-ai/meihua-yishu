from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from typing import Any

BAD_TEXT_MARKERS = ["�", "?", "撠", "擃", "嚗", "韏", "蝯", "鞈", "甇"]


class FlowFailure(AssertionError):
    pass


def request_json(base_url: str, method: str, path: str, body: dict[str, Any] | None = None) -> tuple[int, Any]:
    data = None
    headers = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{base_url}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = raw
        return exc.code, payload


def request_text(base_url: str, path: str) -> tuple[int, str]:
    with urllib.request.urlopen(f"{base_url}{path}", timeout=15) as response:
        return response.status, response.read().decode("utf-8")


def assert_status(label: str, status: int, expected: int, payload: Any = None) -> None:
    if status != expected:
        raise FlowFailure(f"{label}: expected HTTP {expected}, got {status}. Payload: {payload}")


def assert_true(label: str, value: bool) -> None:
    if not value:
        raise FlowFailure(label)


def assert_clean_text(label: str, value: Any) -> None:
    text = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
    found = [marker for marker in BAD_TEXT_MARKERS if marker in text]
    if found:
        raise FlowFailure(f"{label}: found mojibake markers {found}")


def post_divination(base_url: str, path: str, body: dict[str, Any], label: str) -> dict[str, Any]:
    status, payload = request_json(base_url, "POST", path, body)
    assert_status(label, status, 201, payload)
    result = payload["hexagram_result"]
    for key in ["base_hexagram", "changed_hexagram", "mutual_hexagram", "wrong_hexagram", "zong_hexagram"]:
        index = result[key]["index"]
        assert_true(f"{label}: {key} index out of range", 1 <= index <= 64)
        assert_true(f"{label}: {key} has wrong line count", len(result[key]["lines"]) == 6)
    assert_true(f"{label}: moving line out of range", 1 <= result["moving_line"] <= 6)
    return payload


def run(base_url: str) -> list[str]:
    passed: list[str] = []

    status, home = request_text(base_url, "/")
    assert_status("home", status, 200)
    assert_true("home: missing simplified headings", all(item in home for item in ["1. 請卦", "2. 結果", "3. 解卦建議"]))
    assert_true("home: Jigong option should be deleted", "濟公" not in home)
    assert_true("home: Rule Trace should not be visible", "Rule Trace" not in home and "mod1to8" not in home)
    passed.append("home UI headings")

    status, health = request_json(base_url, "GET", "/api/v1/health")
    assert_status("health", status, 200, health)
    assert_true("health: ok false", health.get("ok") is True)
    passed.append("health")

    timestamp_body = {"timestamp": "2026-05-11T22:30:00+08:00", "tzid": "Asia/Taipei"}
    status, normalized = request_json(base_url, "POST", "/api/v1/calendar/normalize", timestamp_body)
    assert_status("calendar normalize", status, 200, normalized)
    assert_true("calendar normalize: missing derived chronology", "derived_chronology" in normalized)
    passed.append("calendar normalize")

    classic_normalized = {
        "lunar_year_branch": "辰",
        "lunar_year_num": 5,
        "lunar_month_num": 12,
        "lunar_day_num": 17,
        "hour_branch": "申",
        "hour_num": 9,
    }
    time_payload = post_divination(
        base_url,
        "/api/v1/divinations/time",
        {"question": "今日合作是否可行？", "normalized": classic_normalized},
        "time divination",
    )
    assert_true("time divination: expected 革", time_payload["hexagram_result"]["base_hexagram"]["name"] == "澤火革")
    passed.append("time divination")

    status, rule = request_json(
        base_url,
        "POST",
        f"/api/v1/divinations/{time_payload['id']}/interpretations",
        {"engine_type": "rule"},
    )
    assert_status("rule interpretation", status, 201, rule)
    interpretation = rule["interpretation"]["interpretation"]
    assert_true("rule interpretation: missing summary", "summary" in interpretation)
    assert_true("rule interpretation: missing recommended actions", interpretation["hexagram_knowledge"]["recommended_actions"])
    assert_clean_text("rule interpretation", interpretation)
    passed.append("rule interpretation")

    status, outcome = request_json(
        base_url,
        "POST",
        f"/api/v1/divinations/{time_payload['id']}/outcomes",
        {"outcome_text": "流程測試：可保存後驗。", "tags": ["flow-test"]},
    )
    assert_status("outcome", status, 201, outcome)
    passed.append("outcome save")

    for path, body, label in [
        ("/api/v1/divinations/object", {"question": "物數流程測試", "object_count": 17, "context_count": 6}, "object divination"),
        ("/api/v1/divinations/sound", {"question": "聲音流程測試", "sound_count": 7, "pause_count": 2}, "sound divination"),
        ("/api/v1/divinations/text", {"question": "字占流程測試", "text": "合作可行", "stroke_count": 42}, "text divination"),
    ]:
        post_divination(base_url, path, body, label)
        passed.append(label)

    status, life = request_json(base_url, "POST", "/api/v1/numerology/life-code", {"code": "19950102"})
    assert_status("life number", status, 200, life)
    assert_true("life number: wrong reduction", life["life_number"] == 9)
    assert_clean_text("life number", life)
    passed.append("life number")

    lost_payload = post_divination(
        base_url,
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
        "lost item time",
    )
    lost = lost_payload["lost_item_interpretation"]
    assert_true("lost item: missing search actions", bool(lost["search_actions"]))
    assert_clean_text("lost item", lost)
    passed.append("lost item time")

    post_divination(
        base_url,
        "/api/v1/divinations/lost-item",
        {
            "question_text": "鑰匙不見，先往哪裡找？",
            "item_name": "鑰匙",
            "method": "one_number",
            "numbers": [14],
        },
        "lost item one-number",
    )
    passed.append("lost item one-number")

    status, hexagram = request_json(base_url, "GET", "/api/v1/hexagrams/49")
    assert_status("hexagram 49", status, 200, hexagram)
    assert_true("hexagram 49: wrong name", hexagram["name"] == "澤火革")
    passed.append("hexagram knowledge")

    status, ai = request_json(base_url, "GET", "/api/v1/ai/status")
    assert_status("ai status", status, 200, ai)
    passed.append("ai status")

    return passed


def wait_for_server(base_url: str, seconds: int) -> None:
    deadline = time.time() + seconds
    last_error = None
    while time.time() < deadline:
        try:
            request_json(base_url, "GET", "/api/v1/health")
            return
        except Exception as exc:  # pragma: no cover - live smoke helper
            last_error = exc
            time.sleep(1)
    raise FlowFailure(f"Server is not reachable at {base_url}. Last error: {last_error}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run live MVP flow tests against the Meihua Yishu server.")
    parser.add_argument("--base-url", default="http://127.0.0.1:4140")
    parser.add_argument("--wait", type=int, default=0, help="Seconds to wait for the server to become reachable.")
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")
    try:
        if args.wait:
            wait_for_server(base_url, args.wait)
        passed = run(base_url)
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: all live flows completed")
    for item in passed:
        print(f" - {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
