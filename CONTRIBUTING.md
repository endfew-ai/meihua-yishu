# Contributing to `meihua-yishu`

Thank you for contributing to `meihua-yishu`! Whether you are improving calendar policies, expanding classical hexagram annotations, hardening the Django API, or improving MCP/CLI ergonomics, please follow these guidelines.

## Development Setup

```bash
git clone https://github.com/endfew-ai/meihua-yishu.git
cd meihua-yishu
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[all]"
```

## Verification Before Opening a PR

All pull requests must pass the full verification suite:

```bash
# 1. Verify 64-hexagram catalog and classic reference vectors
meihua verify

# 2. Run unit, API, CLI, MCP, and guardrail tests
pytest -v

# 3. Lint and static type check
ruff check src apps config tests
mypy src/meihua_yishu
```

## Architectural Rules for Contributors

1. **Core logic stays in `src/meihua_yishu/`**: Do not add Django imports to `src/meihua_yishu/`. Keep `apps/` as thin persistence, HTTP, and UI adapters.
2. **Preserve deterministic math**: Never delegate modulo remainder math, hexagram flipping, mutual/wrong/zong derivation, or lunar calendar conversion to an LLM.
3. **Add tests for calendar or school rules**: Any new `CalendarPolicy` mode or rule-engine adjustment must include explicit historical or boundary test cases (e.g., `23:00` rollover, `立春` boundary, leap month behavior).
4. **No hardcoded secrets or local paths**: Never commit personal paths, LAN/public IPs, `.env`, or `db.sqlite3`.

## Pull Request Process

1. Fork the repository and create a descriptive branch (`feat/...`, `fix/...`, `docs/...`).
2. Keep commits focused and reference any related issue.
3. Fill out the PR template checklist and confirm CI checks pass.
