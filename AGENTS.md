# AGENTS.md — Coding Agent & Maintainer Guide

This file provides structured context and verification rules for AI coding assistants (such as Codex, Claude Code, Cursor, or Antigravity) and human maintainers working on `meihua-yishu`.

## Repository Layout

- `src/meihua_yishu/`: Standalone, zero-Django Python library (`engine.py`, `calendar.py`, `knowledge.py`, `rules.py`, `ai.py`, `cli.py`, `mcp_server.py`). Strictly typed (`py.typed`, `mypy --strict`).
- `apps/`: Django 5.2 adapters (`accounts`, `calendar_core`, `divinations`, `hexagrams`, `interpretations`, `knowledge`). Must delegate core symbolic computation to `meihua_yishu`.
- `config/`: Hardened Django settings, URLs, WSGI/ASGI, Celery config.
- `tests/`: Pytest suite covering core math, calendar boundaries, AI guardrails, CLI, MCP stdio JSON-RPC, auth, and Django end-to-end API flows.

## Non-Negotiable Invariants

1. **Zero Django inside `src/meihua_yishu/`**: Any PR importing `django` inside `src/meihua_yishu/` must be rejected.
2. **Modular arithmetic without zero**: `mod1to8` and `mod1to6` must always map `8 -> 8`, `6 -> 6`, never `0`.
3. **Pure Qian / Kun mutual rule**: For pure 乾 `(1, 1)` or pure 坤 `(8, 8)`, mutual hexagrams (`互卦`) must derive from the changed hexagram (`變卦`), never the base hexagram.
4. **AI immutability guardrail**: AI narrators (`OllamaProvider`, `OpenAICompatibleProvider`) are strictly read-only. `verify_narrator_output()` must keep `facts` and `rule_trace` pinned to deterministic outputs.
5. **No test regressions on classical vectors**: Changes to `engine.py` or `calendar.py` must preserve the *Guan Mei* (`觀梅占`, `5, 12, 17, 9 -> 澤火革 動初爻`) and *Mudan* (`牡丹占`, `6, 3, 16, 4 -> 天風姤 動五爻`) vectors.

## Standard Verification Commands

```bash
meihua verify
pytest -v
ruff check src apps config tests
mypy src/meihua_yishu
```
