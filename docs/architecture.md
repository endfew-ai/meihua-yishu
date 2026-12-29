# Architecture & Design Principles

`meihua-yishu` is built around **Deterministic Symbolic Computation + Constrained AI Narration**.

## 1. Layer Separation

1. **`meihua_yishu` Core Package (`src/meihua_yishu/`)**
   - Zero Django dependencies.
   - `engine.py`: 8 trigrams (`TRIGRAMS`), 64 King Wen hexagrams (`HEXAGRAM_PAIRS`), zero-free modular arithmetic (`mod1to8`, `mod1to6`), line inversion/reversal, pure Qian/Kun mutual rule, Body/Use (`體用`) determination, and `rule_trace` proofs.
   - `calendar.py`: IANA timezone parsing, DST `fold` disambiguation, leap-second rejection, `civil_midnight` vs. `zi_hour_rollover` (23:00 day increment), and `lunar_new_year` vs. `lichun` (Start of Spring solar-term) year branch anchoring.
   - `knowledge.py` & `rules.py`: Five-Phase (`五行`) interactions, method boundary disclosures, classical source layer weights, repeated-question confidence degradation (*Meng* Hexagram #4 principle), lost-item heuristics, and life-number reductions.
   - `ai.py`: Pluggable `NarratorProvider` protocol (`OllamaProvider`, `OpenAICompatibleProvider`) wrapped with `verify_narrator_output()`.
2. **Agent & CLI Interfaces (`cli.py`, `mcp_server.py`)**
   - `meihua` terminal client for human operators and JSON pipelines.
   - Stdio JSON-RPC 2.0 MCP server (`meihua mcp`) for coding agents.
3. **Django Platform (`apps/`, `config/`)**
   - Thin persistence (`DivinationSession`, `HexagramResult`, `InterpretationRun`, `CaseOutcome`, `ApiKey`), HTTP REST API (`/api/v1/...`), and HTML/JS workbench.

## 2. Deterministic AI Guardrails

When `AI_ENABLED=true`, the narrator receives `deterministic_result` and `rule_based_interpretation` inside a read-only JSON prompt. Before persisting or returning any AI response, `verify_narrator_output()` checks every immutable field (`base_hexagram`, `changed_hexagram`, `mutual_hexagram`, `wrong_hexagram`, `zong_hexagram`, `moving_line`, `body_trigram`, `use_trigram`, `body_use_relation`) and `rule_trace`. If any mutation or omission occurs, the guardrail restores the deterministic ground truth and appends an audit entry to `uncertainties`.
