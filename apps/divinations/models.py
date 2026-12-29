import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class DivinationSession(models.Model):
    METHOD_CHOICES = [
        ("time", "Time"),
        ("object", "Object"),
        ("sound", "Sound"),
        ("text", "Text"),
        ("lost_item", "Lost Item"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="divination_sessions",
        null=True,
        blank=True,
    )
    method = models.CharField(max_length=24, choices=METHOD_CHOICES, default="time")
    question = models.TextField(blank=True)
    source_event = models.JSONField(default=dict, blank=True)
    algorithm_version = models.CharField(max_length=64, default="mhys-time-v1")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.method} {self.id}"


class NormalizedTimeInput(models.Model):
    session = models.OneToOneField(
        DivinationSession, on_delete=models.CASCADE, related_name="normalized_time"
    )
    ts_local = models.CharField(max_length=64, blank=True)
    ts_utc = models.CharField(max_length=64, blank=True)
    tzid = models.CharField(max_length=80, default="Asia/Taipei")
    fold = models.PositiveSmallIntegerField(default=0)
    calendar_mode = models.CharField(max_length=48, default="lunar")
    year_boundary_mode = models.CharField(max_length=48, default="lunar_new_year")
    month_mode = models.CharField(max_length=48, default="lunar_month_number")
    hour_mode = models.CharField(max_length=48, default="branch_23_to_01")
    day_boundary_mode = models.CharField(max_length=48, default="civil_midnight")
    leap_second_policy = models.CharField(max_length=48, default="reject")
    tzdb_version = models.CharField(max_length=48, default="system")
    algorithm_version = models.CharField(max_length=64, default="mhys-time-v1")


class DerivedChronology(models.Model):
    session = models.OneToOneField(
        DivinationSession, on_delete=models.CASCADE, related_name="derived_chronology"
    )
    lunar_year = models.IntegerField(null=True, blank=True)
    lunar_year_branch = models.CharField(max_length=8)
    lunar_year_num = models.PositiveSmallIntegerField()
    lunar_month_num = models.PositiveSmallIntegerField()
    lunar_day_num = models.PositiveSmallIntegerField()
    is_leap_month = models.BooleanField(default=False)
    hour_branch = models.CharField(max_length=8)
    hour_num = models.PositiveSmallIntegerField()


class HexagramResult(models.Model):
    session = models.OneToOneField(
        DivinationSession, on_delete=models.CASCADE, related_name="hexagram_result"
    )
    upper_num = models.PositiveSmallIntegerField()
    lower_num = models.PositiveSmallIntegerField()
    moving_line = models.PositiveSmallIntegerField()
    base_hex_idx = models.PositiveSmallIntegerField()
    changed_hex_idx = models.PositiveSmallIntegerField()
    mutual_hex_idx = models.PositiveSmallIntegerField()
    wrong_hex_idx = models.PositiveSmallIntegerField()
    zong_hex_idx = models.PositiveSmallIntegerField()
    upper_mutual_num = models.PositiveSmallIntegerField()
    lower_mutual_num = models.PositiveSmallIntegerField()
    special_mutual_rule_applied = models.BooleanField(default=False)
    body_trigram = models.CharField(max_length=8)
    use_trigram = models.CharField(max_length=8)
    body_use_policy = models.CharField(max_length=80)
    result_json = models.JSONField(default=dict)
    rule_trace = models.JSONField(default=list, blank=True)


class CaseOutcome(models.Model):
    session = models.ForeignKey(DivinationSession, on_delete=models.CASCADE, related_name="outcomes")
    happened_at = models.DateTimeField(null=True, blank=True)
    outcome_text = models.TextField()
    verified_by = models.CharField(max_length=120, blank=True)
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
