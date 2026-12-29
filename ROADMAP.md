# Roadmap

## Completed in `v1.0.0`
- Pure-Python `meihua_yishu` PyPI package with `py.typed` and `mypy --strict`
- Explicit `CalendarPolicy` (`lunar_new_year` vs. `lichun`, `civil_midnight` vs. `zi_hour_rollover`)
- CLI (`meihua`) and stdio MCP server (`meihua mcp`)
- Read-only AI narrator adapters (`OllamaProvider`, `OpenAICompatibleProvider`) with immutability verification
- Unified rule interpretation engine and hardened Django workbench

## Planned Milestones
- **v1.1 — Classical Commentary & Astronomical Precision**
  - Expand public-domain classical *Zhouyi* line texts (`爻辭`) and *Xiao Xiang* (`小象`) seed packs
  - High-precision astronomical solar-term (`節氣`) table for `month_mode="solar_term_month"` and extended year coverage beyond `1901–2100`
- **v1.2 — Multi-Line Reading Policies & Automated Evaluation**
  - Zhu Xi (`朱熹`) / Nanjing school multi-moving-line policy engine
  - Automated benchmark suite measuring LLM hexagram error rates with vs. without `meihua mcp`
- **v1.3 — Async Worker & Community Extensions**
  - Optional Celery task integration for batch outcome analytics and asynchronous AI synthesis
  - English UI toggle (`en` / `zh-Hant`) for the Django workbench
