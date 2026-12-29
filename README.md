# meihua-yishu (梅花易數確定性演算引擎與全端工作台)

[![Release v1.0.0](https://img.shields.io/badge/release-v1.0.0-black.svg)](https://github.com/endfew-ai/meihua-yishu/releases/tag/v1.0.0)
[![Tests: 40 passed](https://img.shields.io/badge/tests-40%20passed-brightgreen.svg)](#verification--quality-gates)
[![MCP: JSON-RPC 2.0](https://img.shields.io/badge/MCP-stdio%20JSON--RPC%202.0-purple.svg)](docs/mcp.md)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Typed](https://img.shields.io/badge/typing-PEP%20561%20%7C%20mypy%20strict-informational.svg)](src/meihua_yishu/py.typed)

**English** | [繁體中文 (Traditional Chinese)](README.zh-TW.md)

**`meihua-yishu`** is a deterministic symbolic computation library, CLI, zero-dependency MCP server, and self-hosted Django workbench for **Mei Hua Yi Shu (Plum Blossom Numerology / 梅花易數)** and **East-Asian Lunar-Sexagenary Chronology**.

Its core architectural invariant is **strict separation between verifiable symbolic math and read-only LLM narration**:

> Large Language Models routinely hallucinate modulo-8/6 remainder mapping (zero-free modular indexing), 6-line bit inversions (mutated, mutual, opposite, and reverse hexagrams), and civil-to-lunar calendar boundary shifts (23:00 *Zi* hour rollover and Start of Spring *Lichun* year boundaries).
>
> `meihua-yishu` solves this by computing every hexagram, trigram, Five-Phase (`五行`) relation, and `rule_trace` proof deterministically in pure Python—then enforcing structural immutability guardrails (`verify_narrator_output`) so any connected AI narrator (Ollama or OpenAI-compatible) can explain results without ever altering underlying facts.

---

## Architecture Overview

```mermaid
flowchart LR
    Input["Civil Time / Numbers / Inquiry"] --> Cal["CalendarPolicy Engine\n(IANA ZoneInfo + Lunar / Lichun / Zi-Hour)"]
    Cal --> Engine["Deterministic Hexagram Engine\n(Pure Python, Zero Django Dependency)"]
    Engine --> Rules["Unified Five-Phase Rule Engine\n(Body/Use, Boundaries, Confidence)"]
    Rules --> Outputs["SDK / CLI (`meihua`) / MCP Server (`meihua mcp`) / REST API"]
    Rules --> Prompt["Read-Only Prompt Builder"]
    Prompt --> LLM["Optional AI Narrator\n(Ollama / OpenAI-Compatible)"]
    LLM --> Guard["Immutability Guardrail\n(`verify_narrator_output`)"]
    Guard --> Outputs
```

### Core Capabilities

1. **Zero-Dependency Pure-Python SDK (`meihua_yishu`)**
   - Full 64-hexagram King Wen catalog (`HEXAGRAM_PAIRS`, `HEXAGRAM_BY_INDEX`, bilingual Pinyin + English titles, Unicode symbols `䷀`–`䷿`, and catalog round-trip self-verification).
   - Deterministic derivation of **Base (`本卦`)**, **Changed (`變卦`)**, **Mutual (`互卦`, including the pure Qian/Kun special rule)**, **Wrong/Opposite (`錯卦`)**, **Zong/Reverse (`綜卦`)**, **Body/Use (`體用`)**, and step-by-step **`rule_trace`** audit trails.
   - Explicit **`CalendarPolicy`** engine supporting IANA timezones, DST `fold` disambiguation, leap-second rejection, `civil_midnight` vs. `zi_hour_rollover` (23:00 day advance), and `lunar_new_year` vs. `lichun` (立春 solar-term) year boundaries.
2. **CLI (`meihua`) & Stdio MCP Server (`meihua mcp`)**
   - Terminal Unicode hexagram renderer and `--json` pipeline mode (`time`, `number`, `hexagram`, `lost-item`, `life-number`, `calendar`, `verify`).
   - Built-in JSON-RPC 2.0 **Model Context Protocol (MCP)** stdio server so coding agents (Codex CLI, Claude Code, Cursor, Antigravity) can call deterministic hexagram and calendar tools directly.
3. **Guardrailed AI Narration (`meihua_yishu.ai`)**
   - Supports local **Ollama** and **OpenAI-compatible** (`/v1/chat/completions`) endpoints.
   - `verify_narrator_output()` pins immutable `facts` and `rule_trace`, automatically restoring deterministic truth and logging an explicit audit warning if an LLM alters any derived value.
4. **Hardened Self-Hosted Django Workbench (`apps/`, `config/`)**
   - Full REST API (`/api/v1/...`), bearer `ApiKey` authentication, outcome tracking (`CaseOutcome`), SQLite/PostgreSQL support, Docker Compose deployment, and Traditional Chinese web workbench.

---

## Quick Start (Python Library & CLI)

### Install Core Package (`Python >= 3.11`)

```bash
# Install directly from the verified v1.0.0 release wheel:
pip install "https://github.com/endfew-ai/meihua-yishu/releases/download/v1.0.0/meihua_yishu-1.0.0-py3-none-any.whl"

# Or install directly from GitHub:
pip install "git+https://github.com/endfew-ai/meihua-yishu.git"

# Or clone and install in editable developer mode:
pip install -e ".[dev]"
```

### Python SDK Example

```python
from meihua_yishu import (
    CalendarPolicy,
    build_rule_interpretation_from_result,
    calculate_time_hexagram,
    normalize_civil_time,
)

# 1. Normalize civil timestamp with explicit policy
chron = normalize_civil_time(
    "2026-05-11T22:30:00+08:00",
    "Asia/Taipei",
    policy=CalendarPolicy(
        year_boundary_mode="lunar_new_year",
        day_boundary_mode="civil_midnight",
    ),
)
d = chron["derived_chronology"]

# 2. Derive deterministic hexagrams + verifiable rule trace
result = calculate_time_hexagram(
    d["lunar_year_num"],
    d["lunar_month_num"],
    d["lunar_day_num"],
    d["hour_num"],
)
print(result["base_hexagram"]["name"], result["base_hexagram"]["english_name"])
print(result["rule_trace"])

# 3. Run deterministic Five-Phase rule reading
reading = build_rule_interpretation_from_result(result, question="Project kickoff timing?")
print(reading["interpretation"]["summary"])
```

### CLI Examples

```bash
# Self-verify 64-hexagram catalog and historical Guan Mei / Mudan vectors
meihua verify

# Cast by civil timestamp with rule reading
meihua time --timestamp "2026-05-11T22:30:00+08:00" --tzid Asia/Taipei --rule

# Cast by explicit numbers in JSON mode
meihua number --upper 17 --lower 23 --moving 40 --json

# Look up King Wen Hexagram #49 (Ge / Revolution)
meihua hexagram 49

# Lost-item spatial search heuristic
meihua lost-item --item "Earbuds" --method one_number --numbers 14 --last-seen "Living room desk"

# Normalize calendar boundary (comparing Lunar New Year vs. Lichun)
meihua calendar "2025-01-31T10:00:00+08:00" --year-boundary lichun --json
```

---

## MCP Integration (For Codex / AI Coding Agents)

Start the zero-dependency stdio MCP server:

```bash
meihua mcp
```

Example MCP client configuration (`codex` / `claude` / `cursor`):

```json
{
  "mcpServers": {
    "meihua-yishu": {
      "command": "meihua",
      "args": ["mcp"]
    }
  }
}
```

Exposed MCP tools:
- `cast_time_hexagram`
- `cast_number_hexagram`
- `lookup_hexagram`
- `analyze_lost_item`
- `calculate_life_number`
- `normalize_chinese_calendar`

See [docs/mcp.md](docs/mcp.md) for full tool schemas and examples.

---

## Self-Hosted Web Workbench & REST API (Django)

Install server extras:

```bash
pip install -e ".[server,dev]"
python manage.py migrate
python manage.py seed_hexagrams
python manage.py seed_interpretation_data
python manage.py runserver
```

Or deploy with Docker Compose (PostgreSQL + Redis + optional Ollama / Caddy / Cloudflared profiles):

```bash
cp .env.example .env
# Edit DJANGO_SECRET_KEY, POSTGRES_PASSWORD, and DJANGO_ALLOWED_HOSTS first
docker compose up -d --build
```

See [docs/architecture.md](docs/architecture.md), [docs/api.md](docs/api.md), and [deploy/EXTERNAL_ACCESS.md](deploy/EXTERNAL_ACCESS.md) for detailed configuration.

---

## Verification, Maintainer Automation & Quality Gates

All core algorithms are pinned against classical Mei Hua Yi Shu reference vectors (such as *Guan Mei* 觀梅占 and *Mudan* 牡丹占), round-trip line/trigram checks across all 64 hexagrams, calendar policy boundaries, AI immutability guardrails, CLI/MCP stdio JSON-RPC contracts, and Django end-to-end API flows.

```bash
meihua verify
pytest -v
ruff check src apps config scripts tests
mypy src/meihua_yishu
```

For maintainers and AI-assisted PR workflows (Codex CLI / GitHub Actions):
- Repository invariants are codified in [`AGENTS.md`](AGENTS.md) so automated reviewers enforce zero Django coupling inside `src/meihua_yishu/`, zero-free modular arithmetic, and read-only LLM immutability guardrails.
- Ready-to-enable GitHub Actions specifications (`CI`, `CodeQL` security analysis, `pip-audit`, production secret guard check, and PyPI Trusted Publishing) are provided in [`docs/workflows/`](docs/workflows/).

---

## Documentation & Governance

- [Architecture Deep Dive](docs/architecture.md)
- [REST API Reference](docs/api.md)
- [MCP Server Guide](docs/mcp.md)
- [CI / Security / Release Workflow Specs](docs/workflows/)
- [Reverse Proxy & External Deployment Guide](deploy/EXTERNAL_ACCESS.md)
- [Agent & Maintainer Guidelines (`AGENTS.md`)](AGENTS.md)
- [Security Policy (`SECURITY.md`)](SECURITY.md)
- [Contributing Guide (`CONTRIBUTING.md`)](CONTRIBUTING.md)
- [Roadmap (`ROADMAP.md`)](ROADMAP.md)
- [Changelog (`CHANGELOG.md`)](CHANGELOG.md)

## License

Released under the [MIT License](LICENSE).
