import uuid

from django.db import models
from django.utils import timezone

from apps.divinations.models import DivinationSession


class InterpretationRun(models.Model):
    ENGINE_CHOICES = [
        ("manual", "Manual"),
        ("rule", "Rule Based"),
        ("ollama", "Ollama"),
        ("openai_compatible", "OpenAI Compatible"),
        ("fallback", "Fallback"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        DivinationSession, on_delete=models.CASCADE, related_name="interpretation_runs"
    )
    engine_type = models.CharField(max_length=32, choices=ENGINE_CHOICES, default="manual")
    model_name = models.CharField(max_length=120, blank=True)
    prompt_version = models.CharField(max_length=64, default="manual-v1")
    structured_output_json = models.JSONField(default=dict, blank=True)
    latency_ms = models.PositiveIntegerField(default=0)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.engine_type} {self.session_id}"
