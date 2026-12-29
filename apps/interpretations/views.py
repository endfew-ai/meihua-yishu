from urllib.parse import urlparse

import requests
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods


def ollama_base_url(endpoint: str) -> str:
    parsed = urlparse(endpoint)
    if not parsed.scheme or not parsed.netloc:
        return endpoint.rstrip("/")
    return f"{parsed.scheme}://{parsed.netloc}"


def installed_ollama_models() -> list[str]:
    try:
        response = requests.get(f"{ollama_base_url(settings.AI_ENDPOINT)}/api/tags", timeout=1.5)
        response.raise_for_status()
        payload = response.json()
        return [item.get("name", "") for item in payload.get("models", []) if item.get("name")]
    except Exception:
        return []


@require_http_methods(["GET"])
def ai_status(request):
    provider = getattr(settings, "AI_PROVIDER", "ollama")
    installed = installed_ollama_models() if provider == "ollama" else []
    endpoint = (
        getattr(settings, "AI_OPENAI_ENDPOINT", "https://api.openai.com/v1/chat/completions")
        if provider == "openai_compatible"
        else settings.AI_ENDPOINT
    )
    return JsonResponse(
        {
            "enabled": settings.AI_ENABLED,
            "provider": provider,
            "endpoint": endpoint,
            "model": settings.AI_MODEL,
            "catalog": settings.AI_MODEL_CATALOG,
            "installed_models": installed,
            "free_local_default": "qwen3:4b",
            "lightweight_fallback": "qwen3:0.6b",
            "notes": [
                "AI is optional and never participates in hexagram calculation.",
                "Guardrails restore deterministic facts and rule_trace if an LLM drifts.",
                "Set AI_ENABLED=true with Ollama or an OpenAI-compatible endpoint to enable narrative synthesis.",
            ],
        }
    )
