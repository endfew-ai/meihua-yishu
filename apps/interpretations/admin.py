from django.contrib import admin

from apps.interpretations.models import InterpretationRun


@admin.register(InterpretationRun)
class InterpretationRunAdmin(admin.ModelAdmin):
    list_display = ("id", "session", "engine_type", "model_name", "prompt_version", "latency_ms", "created_at")
    search_fields = ("session__question", "model_name", "error")
    list_filter = ("engine_type", "prompt_version", "created_at")

