from django.db import models


class CanonicalHexagram(models.Model):
    index = models.PositiveSmallIntegerField(primary_key=True)
    name_zh = models.CharField(max_length=32)
    upper_num = models.PositiveSmallIntegerField()
    lower_num = models.PositiveSmallIntegerField()
    upper_name = models.CharField(max_length=8)
    lower_name = models.CharField(max_length=8)
    unicode_symbol = models.CharField(max_length=4, blank=True)
    lines = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["index"]

    def __str__(self):
        return f"{self.index}. {self.name_zh}"


class CanonicalLine(models.Model):
    hexagram = models.ForeignKey(CanonicalHexagram, on_delete=models.CASCADE, related_name="lines_text")
    line_no = models.PositiveSmallIntegerField()
    line_text = models.TextField(blank=True)
    xiang_text = models.TextField(blank=True)

    class Meta:
        unique_together = [("hexagram", "line_no")]
        ordering = ["hexagram_id", "line_no"]

    def __str__(self):
        return f"{self.hexagram_id} line {self.line_no}"

