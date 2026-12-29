import io
import json
from dataclasses import dataclass
from typing import Any

from meihua_yishu.ai import (
    OllamaProvider,
    OpenAICompatibleProvider,
    generate_ai_narrative,
    verify_narrator_output,
)
from meihua_yishu.engine import calculate_time_hexagram
from meihua_yishu.rules import build_rule_interpretation_from_result


def _baseline():
    result = calculate_time_hexagram(5, 12, 17, 9)
    rule = build_rule_interpretation_from_result(result, question="測試 AI 護欄", method="time")
    return result, rule


def test_guardrail_restores_mutated_facts_and_rule_trace():
    _, baseline = _baseline()
    drifted_candidate = {
        "facts": {
            **baseline["facts"],
            "base_hexagram": "乾為天",
            "moving_line": 6,
            "body_trigram": "坤",
        },
        "rule_trace": ["hallucinated trace"],
        "scripture_evidence": baseline["scripture_evidence"],
        "interpretation": {"summary": "溫和摘要"},
        "alternatives": [],
        "uncertainties": ["模型自行輸出"],
    }
    verified, tampered = verify_narrator_output(drifted_candidate, baseline)
    assert len(tampered) >= 3
    assert verified["facts"] == baseline["facts"]
    assert verified["rule_trace"] == baseline["rule_trace"]
    assert any("Guardrail restored deterministic facts/rule_trace" in u for u in verified["uncertainties"])


@dataclass
class _StubProvider:
    payload: dict[str, Any]
    should_raise: bool = False
    engine_type: str = "ollama"

    def narrate(self, prompt_payload: dict[str, Any], *, model: str, timeout: float = 45.0) -> dict[str, Any]:
        if self.should_raise:
            raise RuntimeError("simulated timeout")
        return self.payload


def test_generate_ai_narrative_disabled_and_error_fallback():
    result, baseline = _baseline()
    engine, model, out, _, err = generate_ai_narrative(
        question="測試",
        hexagram_result=result,
        rule_structured=baseline,
        provider=_StubProvider(payload={}),
        enabled=False,
    )
    assert engine == "fallback"
    assert err == ""
    assert out["facts"] == baseline["facts"]

    engine, model, out, _, err = generate_ai_narrative(
        question="測試",
        hexagram_result=result,
        rule_structured=baseline,
        provider=_StubProvider(payload={}, should_raise=True),
        enabled=True,
        model="qwen3:4b",
    )
    assert engine == "fallback"
    assert model == "qwen3:4b"
    assert "simulated timeout" in err
    assert out["facts"] == baseline["facts"]


def test_generate_ai_narrative_enforces_guardrail_on_live_provider():
    result, baseline = _baseline()
    provider = _StubProvider(
        payload={
            "facts": {"base_hexagram": "錯卦被改掉"},
            "rule_trace": [],
            "interpretation": {"summary": "AI 潤飾說明"},
            "uncertainties": [],
        },
        engine_type="openai_compatible",
    )
    engine, model, out, _, err = generate_ai_narrative(
        question="測試",
        hexagram_result=result,
        rule_structured=baseline,
        provider=provider,
        enabled=True,
        model="gpt-5.4",
    )
    assert engine == "openai_compatible"
    assert err == ""
    assert out["facts"]["base_hexagram"] == "澤火革"
    assert out["rule_trace"] == baseline["rule_trace"]


class _FakeHttpResponse:
    def __init__(self, body: dict[str, Any]):
        self._buf = io.BytesIO(json.dumps(body, ensure_ascii=False).encode("utf-8"))

    def read(self) -> bytes:
        return self._buf.read()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_http_providers_parse_json_responses(monkeypatch):
    def fake_urlopen(req, timeout=45.0):
        url = req.full_url
        if "api/generate" in url:
            return _FakeHttpResponse({"response": json.dumps({"interpretation": {"summary": "ollama ok"}})})
        return _FakeHttpResponse(
            {"choices": [{"message": {"content": json.dumps({"interpretation": {"summary": "openai ok"}})}}]}
        )

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    ollama = OllamaProvider(endpoint="http://localhost:11434/api/generate")
    assert ollama.narrate({"instruction": "x"}, model="qwen3:0.6b")["interpretation"]["summary"] == "ollama ok"

    openai_p = OpenAICompatibleProvider(endpoint="https://api.example.com/v1/chat/completions", api_key="k")
    assert openai_p.narrate({"instruction": "x"}, model="gpt-4o-mini")["interpretation"]["summary"] == "openai ok"
