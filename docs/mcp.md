# MCP Server Integration Guide (`meihua mcp`)

`meihua-yishu` ships with a zero-dependency **Model Context Protocol (MCP)** stdio server (`JSON-RPC 2.0`) so AI coding assistants and tool-calling agents can perform verifiable hexagram and calendar derivations without hallucinating math.

## Running the Server

```bash
meihua mcp
# or
python -m meihua_yishu.cli mcp
```

## Client Configuration

### Codex CLI / Claude Code / Antigravity / Cursor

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

## Available Tools

| Tool | Description |
| --- | --- |
| `cast_time_hexagram` | Derives base/changed/mutual/wrong/zong hexagrams, body/use, Five-Phase rule reading, and `rule_trace` from an ISO timestamp or explicit lunar numbers. |
| `cast_number_hexagram` | Derives hexagram set and rule reading from positive integer seeds. |
| `lookup_hexagram` | Looks up King Wen hexagram `1..64` (Chinese, Pinyin, English, lines, guidance). |
| `analyze_lost_item` | Runs lost-item trigram direction heuristics and search checklist generation. |
| `calculate_life_number` | Computes digit reduction (1–9) with step-by-step trace. |
| `normalize_chinese_calendar` | Converts ISO-8601 timestamps to lunar dates and Earthly Branches under explicit `CalendarPolicy` modes. |
