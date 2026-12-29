from django.contrib import admin

from apps.hexagrams.models import CanonicalHexagram, CanonicalLine


class CanonicalLineInline(admin.TabularInline):
    model = CanonicalLine
    extra = 0


@admin.register(CanonicalHexagram)
class CanonicalHexagramAdmin(admin.ModelAdmin):
    list_display = ("index", "name_zh", "unicode_symbol", "upper_name", "lower_name")
    search_fields = ("name_zh", "upper_name", "lower_name")
    inlines = [CanonicalLineInline]


@admin.register(CanonicalLine)
class CanonicalLineAdmin(admin.ModelAdmin):
    list_display = ("hexagram", "line_no", "line_text")
    list_filter = ("line_no",)
    search_fields = ("hexagram__name_zh", "line_text", "xiang_text")

