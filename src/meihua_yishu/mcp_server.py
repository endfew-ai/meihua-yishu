"""Zero-dependency JSON-RPC 2.0 stdio MCP server exposing deterministic Mei Hua tools."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from meihua_yishu.calendar import CalendarPolicy, normalize_civil_time
from meihua_yishu.engine import (
    calculate_number_hexagram,
    calculate_time_hexagram,
    hexagram_by_index,
)
from meihua_yishu.knowledge import analyze_lost_item, calculate_life_number, hexagram_knowledge
from meihua_yishu.rules import build_rule_interpretation_from_result

SERVER_INFO = {
    "name": "meihua-yishu",
    "version": "1.0.0",
}

PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "cast_time_hexagram",
        "description": (
            "Deterministically derive a Mei Hua Yi Shu hexagram set (base, changed, mutual, "
            "wrong, zong, body/use, Five-Phase rule reading, and verifiable rule_trace) from an "
            "ISO timestamp and IANA timezone or explicit lunar numbers."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "timestamp": {"type": "string", "description": "ISO-8601 timestamp (e.g. 2026-05-11T22:30:00+08:00)"},
                "tzid": {"type": "string", "default": "Asia/Taipei"},
                "year_boundary_mode": {"type": "string", "enum": ["lunar_new_year", "lichun"], "default": "lunar_new_year"},
                "day_boundary_mode": {"type": "string", "enum": ["civil_midnight", "zi_hour_rollover"], "default": "civil_midnight"},
                "year_num": {"type": "integer", "minimum": 1},
                "month_num": {"type": "integer", "minimum": 1},
                "day_num": {"type": "integer", "minimum": 1},
                "hour_num": {"type": "integer", "minimum": 1},
                "question": {"type": "string", "default": ""},
            },
        },
    },
    {
        "name": "cast_number_hexagram",
        "description": "Deterministically derive a hexagram set and rule interpretation from positive integer seeds.",
        "inputSchema": {
            "type": "object",
            "required": ["upper_seed", "lower_seed"],
            "properties": {
                "upper_seed": {"type": "integer", "minimum": 1},
                "lower_seed": {"type": "integer", "minimum": 1},
                "moving_seed": {"type": "integer", "minimum": 1},
                "question": {"type": "string", "default": ""},
            },
        },
    },
    {
        "name": "lookup_hexagram",
        "description": "Look up King Wen hexagram metadata (Chinese, Pinyin, English, lines, and guidance) by index 1..64.",
        "inputSchema": {
            "type": "object",
            "required": ["index"],
            "properties": {
                "index": {"type": "integer", "minimum": 1, "maximum": 64},
            },
        },
    },
    {
        "name": "analyze_lost_item",
        "description": "Deterministically compute lost-item directional trigrams, search checklist, and rule consistency score.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "item_name": {"type": "string", "default": ""},
                "method": {"type": "string", "enum": ["meihua_time", "one_number", "two_numbers"], "default": "one_number"},
                "numbers": {"type": "array", "items": {"type": "integer", "minimum": 1}},
                "timestamp": {"type": "string"},
                "tzid": {"type": "string", "default": "Asia/Taipei"},
                "last_seen_context": {"type": "string", "default": ""},
                "theft_suspected": {"type": "string", "enum": ["unspecified", "no", "yes"], "default": "unspecified"},
            },
        },
    },
    {
        "name": "calculate_life_number",
        "description": "Reduce digits deterministically to life number archetype (1..9) with rule trace.",
        "inputSchema": {
            "type": "object",
            "required": ["code"],
            "properties": {"code": {"type": "string"}},
        },
    },
    {
        "name": "normalize_chinese_calendar",
        "description": "Normalize an ISO-8601 timestamp into lunar year/month/day and Earthly Branch hour.",
        "inputSchema": {
            "type": "object",
            "required": ["timestamp"],
            "properties": {
                "timestamp": {"type": "string"},
                "tzid": {"type": "string", "default": "Asia/Taipei"},
                "year_boundary_mode": {"type": "string", "enum": ["lunar_new_year", "lichun"], "default": "lunar_new_year"},
                "day_boundary_mode": {"type": "string", "enum": ["civil_midnight", "zi_hour_rollover"], "default": "civil_midnight"},
            },
        },
    },
]


def dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Execute a deterministic MCP tool call and return JSON-serializable output."""
    if name == "cast_time_hexagram":
        question = str(arguments.get("question", ""))
        chronology = None
        if all(k in arguments for k in ("year_num", "month_num", "day_num", "hour_num")):
            result = calculate_time_hexagram(
                int(arguments["year_num"]),
                int(arguments["month_num"]),
                int(arguments["day_num"]),
                int(arguments["hour_num"]),
            )
        elif arguments.get("timestamp"):
            policy = CalendarPolicy(
                year_boundary_mode=arguments.get("year_boundary_mode", "lunar_new_year"),
                day_boundary_mode=arguments.get("day_boundary_mode", "civil_midnight"),
            )
            chronology = normalize_civil_time(
                str(arguments["timestamp"]),
                str(arguments.get("tzid", "Asia/Taipei")),
                policy=policy,
            )
            derived = chronology["derived_chronology"]
            result = calculate_time_hexagram(
                derived["lunar_year_num"],
                derived["lunar_month_num"],
                derived["lunar_day_num"],
                derived["hour_num"],
            )
        else:
            raise ValueError("Provide either timestamp or explicit (year_num, month_num, day_num, hour_num)")
        reading = build_rule_interpretation_from_result(result, question=question, method="time")
        return {"chronology": chronology, "hexagram_result": result, "rule_interpretation": reading}

    if name == "cast_number_hexagram":
        result = calculate_number_hexagram(
            int(arguments["upper_seed"]),
            int(arguments["lower_seed"]),
            int(arguments["moving_seed"]) if arguments.get("moving_seed") is not None else None,
        )
        reading = build_rule_interpretation_from_result(
            result,
            question=str(arguments.get("question", "")),
            method="object",
        )
        return {"hexagram_result": result, "rule_interpretation": reading}

    if name == "lookup_hexagram":
        idx = int(arguments["index"])
        return {**hexagram_by_index(idx), "knowledge_profile": hexagram_knowledge(idx)}

    if name == "analyze_lost_item":
        chronology = None
        if arguments.get("timestamp"):
            chronology = normalize_civil_time(
                str(arguments["timestamp"]),
                str(arguments.get("tzid", "Asia/Taipei")),
            )["derived_chronology"]
        return analyze_lost_item(
            item_name=str(arguments.get("item_name", "")),
            method=str(arguments.get("method", "one_number")),
            numbers=[int(x) for x in arguments.get("numbers", [])],
            chronology=chronology,
            last_seen_context=str(arguments.get("last_seen_context", "")),
            theft_suspected=str(arguments.get("theft_suspected", "unspecified")),
        )

    if name == "calculate_life_number":
        return calculate_life_number(str(arguments["code"]))

    if name == "normalize_chinese_calendar":
        policy = CalendarPolicy(
            year_boundary_mode=arguments.get("year_boundary_mode", "lunar_new_year"),
            day_boundary_mode=arguments.get("day_boundary_mode", "civil_midnight"),
        )
        return normalize_civil_time(
            str(arguments["timestamp"]),
            str(arguments.get("tzid", "Asia/Taipei")),
            policy=policy,
        )

    raise KeyError(f"Unknown tool: {name}")


def handle_rpc_message(message: dict[str, Any]) -> dict[str, Any] | None:
    """Process one JSON-RPC 2.0 request and return a response dict (or None for notifications)."""
    msg_id = message.get("id")
    method = message.get("method")
    params = message.get("params") or {}

    if method == "notifications/initialized" or msg_id is None:
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        tool_name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            payload = dispatch_tool(tool_name, arguments)
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [
                        {"type": "text", "text": json.dumps(payload, ensure_ascii=False)}
                    ],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": str(exc)}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
    """Run line-delimited JSON-RPC 2.0 MCP server loop over stdio."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for raw_line in in_stream:
        line = raw_line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle_rpc_message(request)
        except json.JSONDecodeError as exc:
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
        if response is not None:
            out_stream.write(json.dumps(response, ensure_ascii=False) + "\n")
            out_stream.flush()
    return 0
