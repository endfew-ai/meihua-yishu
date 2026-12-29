from django.contrib import admin

from apps.knowledge.models import Commentary, CommentarySource


@admin.register(CommentarySource)
class CommentarySourceAdmin(admin.ModelAdmin):
    list_display = ("title", "edition", "locale", "authority_level", "created_at")
    search_fields = ("title", "edition")
    list_filter = ("authority_level", "locale")


@admin.register(Commentary)
class CommentaryAdmin(admin.ModelAdmin):
    list_display = ("source", "hexagram", "line", "title", "version", "created_at")
    search_fields = ("title", "body", "hexagram__name_zh", "source__title")
    list_filter = ("source", "version")

