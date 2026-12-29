"""Django interpretation service bridging ORM evidence/sessions with `meihua_yishu`."""

from __future__ import annotations

from typing import Any

from django.conf import settings

from apps.knowledge.models import Commentary
from meihua_yishu.ai import (
    OllamaProvider,
    OpenAICompatibleProvider,
    generate_ai_narrative,
)
from meihua_yishu.ai import build_ai_prompt as _core_build_ai_prompt
from meihua_yishu.rules import (
    CORE_HEXAGRAM_TAGS,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    METHOD_BOUNDARIES,
    SOURCE_LAYER_WEIGHTS,
    TRIGRAM_ELEMENTS,
    build_rule_interpretation_from_result,
    confidence_profile,
    core_hexagram_tags,
    method_boundary_for,
    phase_for_moving_line,
    reading_priority_for_single_moving_line,
    relation_between,
    source_layer_summary,
)


def build_scripture_evidence(base_index: int, moving_line: int) -> list[dict[str, Any]]:
    """Query DB commentaries for the base hexagram and moving line."""
    evidence: list[dict[str, Any]] = []
    for item in (
        Commentary.objects.filter(hexagram_id=base_index, line__isnull=True)
        .select_related("source")[:5]
    ):
        evidence.append(
            {
                "source": item.source.title,
                "scope": "commentary",
                "title": item.title,
                "text": item.body,
            }
        )
    for item in (
        Commentary.objects.filter(hexagram_id=base_index, line__line_no=moving_line)
        .select_related("source")[:3]
    ):
        evidence.append(
            {
                "source": item.source.title,
                "scope": "moving_line",
                "title": item.title,
                "text": item.body,
            }
        )
    return evidence


def build_rule_interpretation(session) -> dict[str, Any]:
    """Assemble deterministic rule-based reading for a DivinationSession."""
    result = session.hexagram_result.result_json
    base_index = result["base_hexagram"]["index"]
    moving_line = result["moving_line"]
    extra_evidence = build_scripture_evidence(base_index, moving_line)

    repeated_count = 0
    if session.question.strip():
        repeated_count = (
            session.__class__.objects.filter(
                method=session.method,
                question__iexact=session.question.strip(),
            )
            .exclude(id=session.id)
            .count()
        )

    return build_rule_interpretation_from_result(
        result,
        question=session.question,
        method=session.method,
        repeated_count=repeated_count,
        extra_evidence=extra_evidence,
    )


def fallback_interpretation(session) -> dict[str, Any]:
    """Build deterministic rule interpretation with explicit AI fallback notice."""
    structured = build_rule_interpretation(session)
    structured["uncertainties"].append("AI disabled or unavailable; rule-based interpretation was used.")
    return structured


def build_ai_prompt(session, rule_structured: dict[str, Any], profile: str = "humanized") -> dict[str, Any]:
    """Build read-only AI prompt payload for a DivinationSession."""
    return _core_build_ai_prompt(
        question=session.question,
        hexagram_result=session.hexagram_result.result_json,
        rule_structured=rule_structured,
        profile=profile,
    )


def generate_ai_interpretation(
    session,
    *,
    model_name: str | None = None,
    profile: str = "humanized",
    provider_name: str | None = None,
) -> tuple[str, str, dict[str, Any], int, str]:
    """Invoke configured AI narrator with immutability guardrail and safe fallback."""
    rule_structured = build_rule_interpretation(session)
    selected_provider = provider_name or getattr(settings, "AI_PROVIDER", "ollama")
    selected_model = model_name or settings.AI_MODEL

    if selected_provider == "openai_compatible":
        provider = OpenAICompatibleProvider(
            endpoint=getattr(
                settings,
                "AI_OPENAI_ENDPOINT",
                "https://api.openai.com/v1/chat/completions",
            ),
            api_key=getattr(settings, "AI_API_KEY", ""),
        )
    else:
        provider = OllamaProvider(endpoint=settings.AI_ENDPOINT)

    return generate_ai_narrative(
        question=session.question,
        hexagram_result=session.hexagram_result.result_json,
        rule_structured=rule_structured,
        provider=provider,
        enabled=settings.AI_ENABLED,
        model=selected_model,
        profile=profile,
    )


__all__ = [
    "CORE_HEXAGRAM_TAGS",
    "ELEMENT_CONTROLS",
    "ELEMENT_GENERATES",
    "METHOD_BOUNDARIES",
    "SOURCE_LAYER_WEIGHTS",
    "TRIGRAM_ELEMENTS",
    "build_ai_prompt",
    "build_rule_interpretation",
    "build_scripture_evidence",
    "confidence_profile",
    "core_hexagram_tags",
    "fallback_interpretation",
    "generate_ai_interpretation",
    "method_boundary_for",
    "phase_for_moving_line",
    "reading_priority_for_single_moving_line",
    "relation_between",
    "source_layer_summary",
]
