"""Read-only AI narrator adapters with deterministic immutability guardrails."""

from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from typing import Any, Protocol

IMMUTABLE_FACT_KEYS = (
    "base_hexagram",
    "changed_hexagram",
    "mutual_hexagram",
    "wrong_hexagram",
    "zong_hexagram",
    "moving_line",
    "body_trigram",
    "use_trigram",
    "body_use_relation",
)

PROFILES: dict[str, str] = {
    "humanized": "用溫和、清楚、可執行的語氣，把卦象轉成生活建議。",
    "research": "偏文獻與規則說明，保留來源、限制與不確定性。",
    "concise": "只輸出重點、風險與下一步。",
}


class NarratorProvider(Protocol):
    """Protocol for AI narrator backends that strictly read deterministic results."""

    engine_type: str

    def narrate(self, prompt_payload: dict[str, Any], *, model: str, timeout: float = 45.0) -> dict[str, Any]:
        """Generate structured JSON narrative from the read-only prompt payload."""
        ...


@dataclass(frozen=True)
class OllamaProvider:
    """Local Ollama HTTP narrator adapter."""

    endpoint: str = "http://ollama:11434/api/generate"
    engine_type: str = "ollama"

    def narrate(self, prompt_payload: dict[str, Any], *, model: str, timeout: float = 45.0) -> dict[str, Any]:
        body = json.dumps(
            {
                "model": model,
                "prompt": json.dumps(prompt_payload, ensure_ascii=False),
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.35, "top_p": 0.9},
            },
            ensure_ascii=False,
        ).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        raw = payload.get("response", "{}")
        parsed = json.loads(raw) if isinstance(raw, str) else raw
        if not isinstance(parsed, dict):
            raise ValueError("Ollama response payload must decode to a JSON object")
        return parsed


@dataclass(frozen=True)
class OpenAICompatibleProvider:
    """OpenAI-compatible `/v1/chat/completions` JSON narrator adapter."""

    endpoint: str = "https://api.openai.com/v1/chat/completions"
    api_key: str = ""
    engine_type: str = "openai_compatible"

    def narrate(self, prompt_payload: dict[str, Any], *, model: str, timeout: float = 45.0) -> dict[str, Any]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        body = json.dumps(
            {
                "model": model,
                "temperature": 0.35,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": prompt_payload["instruction"]},
                    {"role": "user", "content": json.dumps(prompt_payload, ensure_ascii=False)},
                ],
            },
            ensure_ascii=False,
        ).encode("utf-8")
        req = urllib.request.Request(self.endpoint, data=body, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        parsed = json.loads(content) if isinstance(content, str) else content
        if not isinstance(parsed, dict):
            raise ValueError("OpenAI-compatible response must decode to a JSON object")
        return parsed


def build_ai_prompt(
    *,
    question: str,
    hexagram_result: dict[str, Any],
    rule_structured: dict[str, Any],
    profile: str = "humanized",
) -> dict[str, Any]:
    """Build a constrained JSON prompt that locks deterministic facts."""
    return {
        "instruction": (
            "你是梅花易數解讀助手，不是起卦引擎。"
            "只能根據 deterministic_result 與 rule_based_interpretation 解釋，"
            "不可改動卦象、動爻、體用或任何演算結果。請輸出 JSON。"
        ),
        "required_json_fields": [
            "facts",
            "rule_trace",
            "scripture_evidence",
            "interpretation",
            "alternatives",
            "uncertainties",
        ],
        "style": {
            "profile": profile,
            "tone": PROFILES.get(profile, PROFILES["humanized"]),
            "interpretation_shape": [
                "先說白話結論",
                "再說卦象依據",
                "最後給 2 到 4 個行動建議",
            ],
            "humanization_rules": [
                "不要恐嚇使用者。",
                "不要宣稱必然發生。",
                "保留 rule_trace 與 uncertainties。",
            ],
        },
        "question": question,
        "deterministic_result": hexagram_result,
        "rule_based_interpretation": rule_structured,
    }


def verify_narrator_output(
    candidate: dict[str, Any],
    baseline_rule_output: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """Enforce deterministic immutability: restore facts and rule_trace if AI mutated them."""
    verified = dict(candidate)
    baseline_facts = baseline_rule_output["facts"]
    baseline_trace = list(baseline_rule_output["rule_trace"])
    tampered: list[str] = []

    candidate_facts = verified.get("facts")
    if not isinstance(candidate_facts, dict):
        tampered.append("facts missing or non-object")
    else:
        for key in IMMUTABLE_FACT_KEYS:
            if candidate_facts.get(key) != baseline_facts.get(key):
                tampered.append(
                    f"facts.{key} mutated ({candidate_facts.get(key)!r} != {baseline_facts.get(key)!r})"
                )

    if verified.get("rule_trace") != baseline_trace:
        tampered.append("rule_trace mutated or omitted")

    # Always pin deterministic ground-truth facts, rule_trace, and baseline fallback sections.
    verified["facts"] = dict(baseline_facts)
    verified["rule_trace"] = baseline_trace
    if not isinstance(verified.get("scripture_evidence"), list):
        verified["scripture_evidence"] = list(baseline_rule_output.get("scripture_evidence", []))
    if "interpretation" not in verified or verified["interpretation"] in (None, ""):
        verified["interpretation"] = baseline_rule_output["interpretation"]
    if not isinstance(verified.get("alternatives"), list):
        verified["alternatives"] = list(baseline_rule_output.get("alternatives", []))

    uncertainties = verified.get("uncertainties")
    if not isinstance(uncertainties, list):
        uncertainties = list(baseline_rule_output.get("uncertainties", []))
    else:
        uncertainties = [str(item) for item in uncertainties]

    if tampered:
        uncertainties.append(
            "Guardrail restored deterministic facts/rule_trace after AI drift: "
            + "; ".join(tampered)
        )
    verified["uncertainties"] = uncertainties
    return verified, tampered


def generate_ai_narrative(
    *,
    question: str,
    hexagram_result: dict[str, Any],
    rule_structured: dict[str, Any],
    provider: NarratorProvider | None = None,
    enabled: bool = False,
    model: str = "qwen3:0.6b",
    profile: str = "humanized",
    timeout: float = 45.0,
) -> tuple[str, str, dict[str, Any], int, str]:
    """Run AI narrator if enabled, enforcing guardrails and safe deterministic fallback."""
    started = time.perf_counter()
    fallback = dict(rule_structured)
    fallback["uncertainties"] = [
        *rule_structured.get("uncertainties", []),
    ]

    if not enabled or provider is None:
        fallback["uncertainties"].append("AI disabled or unavailable; rule-based interpretation was used.")
        return "fallback", "", fallback, 0, ""

    prompt = build_ai_prompt(
        question=question,
        hexagram_result=hexagram_result,
        rule_structured=rule_structured,
        profile=profile,
    )
    try:
        raw_output = provider.narrate(prompt, model=model, timeout=timeout)
        guarded, _ = verify_narrator_output(raw_output, rule_structured)
        latency_ms = int((time.perf_counter() - started) * 1000)
        return provider.engine_type, model, guarded, latency_ms, ""
    except Exception as exc:  # AI must never block deterministic divination.
        latency_ms = int((time.perf_counter() - started) * 1000)
        fallback["uncertainties"].append("AI disabled or unavailable; rule-based interpretation was used.")
        fallback["uncertainties"].append(f"AI failed: {exc}")
        return "fallback", model, fallback, latency_ms, str(exc)
