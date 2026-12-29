from django.contrib import admin
from django.urls import path

from apps.accounts import views as account_views
from apps.calendar_core import views as calendar_views
from apps.divinations import views as divination_views
from apps.hexagrams import views as hexagram_views
from apps.interpretations import views as interpretation_views

urlpatterns = [
    path("", divination_views.workbench, name="workbench"),
    path("admin/", admin.site.urls),
    path("api/v1/health", divination_views.health, name="health"),
    path("api/v1/ai/status", interpretation_views.ai_status, name="ai-status"),
    path("api/v1/calendar/normalize", calendar_views.normalize_time, name="normalize-time"),
    path("api/v1/divinations/time", divination_views.create_time_divination, name="time-divination"),
    path("api/v1/divinations/object", divination_views.create_number_divination, {"method": "object"}, name="object-divination"),
    path("api/v1/divinations/sound", divination_views.create_number_divination, {"method": "sound"}, name="sound-divination"),
    path("api/v1/divinations/text", divination_views.create_number_divination, {"method": "text"}, name="text-divination"),
    path("api/v1/divinations/lost-item", divination_views.create_lost_item_divination, name="lost-item-divination"),
    path("api/v1/numerology/life-code", divination_views.analyze_life_number, name="life-number"),
    path("api/v1/divinations/<uuid:session_id>", divination_views.get_divination, name="get-divination"),
    path(
        "api/v1/divinations/<uuid:session_id>/interpretations",
        divination_views.create_interpretation,
        name="create-interpretation",
    ),
    path(
        "api/v1/divinations/<uuid:session_id>/outcomes",
        divination_views.create_outcome,
        name="create-outcome",
    ),
    path("api/v1/hexagrams/<int:index>", hexagram_views.get_hexagram, name="get-hexagram"),
    path("api/v1/api-keys", account_views.create_api_key, name="create-api-key"),
    path("api/v1/api-keys/<uuid:key_id>", account_views.delete_api_key, name="delete-api-key"),
]
