from django.contrib import admin

from apps.divinations.models import (
    CaseOutcome,
    DerivedChronology,
    DivinationSession,
    HexagramResult,
    NormalizedTimeInput,
)


class NormalizedTimeInline(admin.StackedInline):
    model = NormalizedTimeInput
    extra = 0


class DerivedChronologyInline(admin.StackedInline):
    model = DerivedChronology
    extra = 0


class HexagramResultInline(admin.StackedInline):
    model = HexagramResult
    extra = 0


class CaseOutcomeInline(admin.StackedInline):
    model = CaseOutcome
    extra = 0


@admin.register(DivinationSession)
class DivinationSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "method", "user", "question", "algorithm_version", "created_at")
    search_fields = ("id", "question", "user__username", "user__email")
    list_filter = ("method", "algorithm_version", "created_at")
    inlines = [NormalizedTimeInline, DerivedChronologyInline, HexagramResultInline, CaseOutcomeInline]


@admin.register(CaseOutcome)
class CaseOutcomeAdmin(admin.ModelAdmin):
    list_display = ("session", "verified_by", "happened_at", "created_at")
    search_fields = ("outcome_text", "verified_by", "session__question")

