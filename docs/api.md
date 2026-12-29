# REST API Reference

Base URL: `/api/v1`

## Health & AI Status

- `GET /api/v1/health` — Returns `{"ok": true, "app": "meihua-yishu"}`.
- `GET /api/v1/ai/status` — Returns configured provider (`ollama` / `openai_compatible`), active model, model catalog, and locally installed Ollama tags.

## Calendar Normalization

- `POST /api/v1/calendar/normalize`

```json
{
  "timestamp": "2026-05-11T22:30:00+08:00",
  "tzid": "Asia/Taipei",
  "year_boundary_mode": "lunar_new_year",
  "day_boundary_mode": "civil_midnight"
}
```

## Divination Casting

- `POST /api/v1/divinations/time` — Accepts either civil `timestamp` + `tzid` or pre-normalized `normalized` lunar branch numbers.
- `POST /api/v1/divinations/object` — Requires positive `object_count`; optional `context_count`, `moving_count`.
- `POST /api/v1/divinations/sound` — Requires positive `sound_count`; optional `pause_count`, `moving_count`.
- `POST /api/v1/divinations/text` — Requires `text`; optional `stroke_count`, `moving_count`.
- `POST /api/v1/divinations/lost-item` — Accepts `method` (`meihua_time`, `one_number`, `two_numbers`), `numbers`, `item_name`, `last_seen_context`, `theft_suspected`.
- `POST /api/v1/numerology/life-code` — Accepts `{"code": "19950102"}` and returns deterministic 1–9 reduction with trace.

## Interpretations, Outcomes & Lookup

- `GET /api/v1/divinations/<uuid:session_id>` — Retrieve session, chronology, hexagram set, interpretations, and outcomes (`Authorization: Bearer <api_key>` required for user-owned sessions).
- `POST /api/v1/divinations/<uuid:session_id>/interpretations` — `engine_type`: `rule`, `manual`, `ollama`, or `openai_compatible`.
- `POST /api/v1/divinations/<uuid:session_id>/outcomes` — Record real-world verification outcomes (`outcome_text`, `tags`).
- `GET /api/v1/hexagrams/<int:index>` — Retrieve King Wen hexagram `1..64`, lines, knowledge profile, and stored commentaries.
- `POST /api/v1/api-keys` & `DELETE /api/v1/api-keys/<uuid:key_id>` — Authenticated session endpoints to issue or revoke `mhys_...` Bearer API keys.
