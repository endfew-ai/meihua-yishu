from django.db import models
from django.utils import timezone

from apps.hexagrams.models import CanonicalHexagram, CanonicalLine


class CommentarySource(models.Model):
    AUTHORITY_CHOICES = [
        ("canonical", "Canonical"),
        ("classical", "Classical"),
        ("editorial", "Editorial"),
        ("ai_assisted", "AI Assisted"),
    ]

    title = models.CharField(max_length=180)
    edition = models.CharField(max_length=180, blank=True)
    source_url = models.URLField(blank=True)
    locale = models.CharField(max_length=24, default="zh-Hant")
    authority_level = models.CharField(max_length=32, choices=AUTHORITY_CHOICES, default="editorial")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["title", "edition"]

    def __str__(self):
        return self.title


class Commentary(models.Model):
    source = models.ForeignKey(CommentarySource, on_delete=models.PROTECT, related_name="commentaries")
    hexagram = models.ForeignKey(
        CanonicalHexagram, on_delete=models.CASCADE, related_name="commentaries"
    )
    line = models.ForeignKey(
        CanonicalLine, on_delete=models.CASCADE, related_name="commentaries", null=True, blank=True
    )
    title = models.CharField(max_length=180, blank=True)
    body = models.TextField()
    version = models.CharField(max_length=64, default="v1")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["hexagram_id", "line_id", "source_id"]

    def __str__(self):
        return self.title or f"{self.source} / {self.hexagram}"

