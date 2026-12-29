# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-29

### Added
- Extracted pure-Python, zero-Django `meihua_yishu` package (`src/meihua_yishu/`) with PEP 561 `py.typed` markers and strict `mypy` typing.
- Bilingual (Chinese + Pinyin + English) King Wen 64-hexagram metadata and Unicode terminal diagram renderer.
- Selectable `CalendarPolicy` boundaries: `zi_hour_rollover` (23:00 day advance) and `lichun` (立春 solar-term year boundary), in addition to `civil_midnight` and `lunar_new_year`.
- `meihua` CLI (`time`, `number`, `hexagram`, `lost-item`, `life-number`, `calendar`, `verify`, `mcp`).
- Zero-dependency JSON-RPC 2.0 stdio MCP server (`meihua mcp`) exposing 6 deterministic tools for coding agents.
- `OpenAICompatibleProvider` narrator adapter alongside `OllamaProvider`, protected by `verify_narrator_output()` deterministic immutability guardrails.
- Standard Django migrations, production `DJANGO_SECRET_KEY` safety guard, GitHub Actions CI/Security/Release workflows, Dependabot, and bilingual documentation.

### Fixed
- Unified `confidence_profile()` and `reading_priority_for_single_moving_line()` schemas between the backend rule engine and `workbench.js` UI.
- Removed duplicate `clearReadingLoading()` definition in `static/js/workbench.js`.
- Replaced multi-MB unreferenced PNG fallback in `templates/workbench.html` with optimized WebP.
