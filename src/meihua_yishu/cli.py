"""Command-line interface (`meihua`) for deterministic Mei Hua Yi Shu operations."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from meihua_yishu.calendar import CalendarPolicy, normalize_civil_time
from meihua_yishu.engine import (
    calculate_number_hexagram,
    calculate_time_hexagram,
    format_hexagram_diagram,
    hexagram_by_index,
    validate_hexagram_catalog,
)
from meihua_yishu.knowledge import analyze_lost_item, calculate_life_number, hexagram_knowledge
from meihua_yishu.mcp_server import run_stdio_server
from meihua_yishu.rules import build_rule_interpretation_from_result


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8")


def _print_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _print_hexagram_summary(result: dict[str, Any], reading: dict[str, Any] | None = None) -> None:
    moving_line = result["moving_line"]
    print("=== 本卦 (Base) ===")
    print(format_hexagram_diagram(result["base_hexagram"], moving_line=moving_line))
    print(f"\n動爻 (Moving Line): {moving_line}")
    bu = result["body_use"]
    print(f"體用 (Body / Use): {bu['body_trigram']} ({bu['body_trigram_en']}) / {bu['use_trigram']} ({bu['use_trigram_en']})")
    print(f"變卦 (Changed): {result['changed_hexagram']['symbol']} {result['changed_hexagram']['name']} ({result['changed_hexagram']['english_name']})")
    print(f"互卦 (Mutual):  {result['mutual_hexagram']['symbol']} {result['mutual_hexagram']['name']} ({result['mutual_hexagram']['english_name']})")
    print(f"錯卦 (Wrong):   {result['wrong_hexagram']['symbol']} {result['wrong_hexagram']['name']}")
    print(f"綜卦 (Zong):    {result['zong_hexagram']['symbol']} {result['zong_hexagram']['name']}")
    if reading:
        interp = reading["interpretation"]
        print(f"\n=== 規則判讀 ===\n{interp['summary']}")
        print(f"體用評估: {interp['body_use_assessment']}")
        print(f"爻位重點: {interp['moving_line_focus']}")


def _cmd_time(args: argparse.Namespace) -> int:
    timestamp = args.timestamp or datetime.now(ZoneInfo(args.tzid)).isoformat(timespec="seconds")
    policy = CalendarPolicy(
        year_boundary_mode=args.year_boundary,
        day_boundary_mode=args.day_boundary,
    )
    norm = normalize_civil_time(timestamp, args.tzid, policy=policy)
    chron = norm["derived_chronology"]
    result = calculate_time_hexagram(
        chron["lunar_year_num"],
        chron["lunar_month_num"],
        chron["lunar_day_num"],
        chron["hour_num"],
    )
    reading = (
        build_rule_interpretation_from_result(result, question=args.question or "", method="time")
        if args.rule
        else None
    )
    if args.json:
        payload: dict[str, Any] = {"chronology": norm, "hexagram_result": result}
        if reading is not None:
            payload["rule_interpretation"] = reading
        _print_json(payload)
    else:
        print(
            f"曆法轉換 ({args.tzid}): 農曆 {chron['lunar_year_branch']}年 "
            f"{chron['lunar_month_num']}月{chron['lunar_day_num']}日 {chron['hour_branch']}時"
        )
        _print_hexagram_summary(result, reading)
    return 0


def _cmd_number(args: argparse.Namespace) -> int:
    result = calculate_number_hexagram(
        args.upper,
        args.lower,
        args.moving,
        method_label=args.method,
    )
    reading = (
        build_rule_interpretation_from_result(result, question=args.question or "", method="object")
        if args.rule
        else None
    )
    if args.json:
        payload: dict[str, Any] = {"hexagram_result": result}
        if reading is not None:
            payload["rule_interpretation"] = reading
        _print_json(payload)
    else:
        _print_hexagram_summary(result, reading)
    return 0


def _cmd_hexagram(args: argparse.Namespace) -> int:
    meta = hexagram_by_index(args.index)
    knowledge = hexagram_knowledge(args.index)
    payload = {**meta, "knowledge_profile": knowledge}
    if args.json:
        _print_json(payload)
    else:
        print(format_hexagram_diagram(meta))
        print(f"\n主旨: {knowledge['gist_summary']}")
        print(f"風險: {knowledge['risk_note']}")
        print(f"建議: {'；'.join(knowledge['recommended_actions'])}")
    return 0


def _cmd_lost_item(args: argparse.Namespace) -> int:
    chronology = None
    if args.method == "meihua_time" or args.timestamp:
        ts = args.timestamp or datetime.now(ZoneInfo(args.tzid)).isoformat(timespec="seconds")
        chronology = normalize_civil_time(ts, args.tzid)["derived_chronology"]
    result = analyze_lost_item(
        item_name=args.item,
        method=args.method,
        numbers=args.numbers,
        chronology=chronology,
        last_seen_context=args.last_seen,
        theft_suspected=args.theft,
    )
    if args.json:
        _print_json(result)
    else:
        _print_hexagram_summary(result)
        lost = result["lost_item_interpretation"]
        print(f"\n=== 失物搜尋建議 ({lost['location_trigram']} · {lost['location_hint']['direction']}) ===")
        print(lost["summary"])
        for idx, action in enumerate(lost["search_actions"], start=1):
            print(f"  {idx}. {action}")
    return 0


def _cmd_life_number(args: argparse.Namespace) -> int:
    payload = calculate_life_number(args.digits)
    if args.json:
        _print_json(payload)
    else:
        arch = payload["archetype"]
        print(f"生命靈數: {payload['life_number']} — {arch['title']} ({arch['symbol']})")
        print(f"特質: {arch['traits']}")
        print(f"陰影: {arch['shadow']}")
        print(f"建議: {arch['advice']}")
    return 0


def _cmd_calendar(args: argparse.Namespace) -> int:
    policy = CalendarPolicy(
        year_boundary_mode=args.year_boundary,
        day_boundary_mode=args.day_boundary,
    )
    payload = normalize_civil_time(args.timestamp, args.tzid, fold=args.fold, policy=policy)
    if args.json:
        _print_json(payload)
    else:
        c = payload["derived_chronology"]
        print(
            f"{payload['ts_local']} -> {c['lunar_year']} ({c['lunar_year_branch']}={c['lunar_year_num']}) "
            f"{'閏' if c['is_leap_month'] else ''}{c['lunar_month_num']}月{c['lunar_day_num']}日 "
            f"{c['hour_branch']}時({c['hour_num']})"
        )
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    errors = validate_hexagram_catalog()
    guan_mei = calculate_time_hexagram(5, 12, 17, 9)
    if guan_mei["base_hexagram"]["name"] != "澤火革" or guan_mei["moving_line"] != 1:
        errors.append("Guan Mei classic vector check failed")
    mudan = calculate_time_hexagram(6, 3, 16, 4)
    if mudan["base_hexagram"]["name"] != "天風姤" or mudan["moving_line"] != 5:
        errors.append("Mudan classic vector check failed")

    report = {
        "ok": not errors,
        "catalog_size": 64,
        "classic_vectors": ["Guan Mei (澤火革 動初爻)", "Mudan (天風姤 動五爻)"],
        "errors": errors,
    }
    if args.json:
        _print_json(report)
    else:
        if errors:
            for err in errors:
                print(f"FAIL: {err}", file=sys.stderr)
        else:
            print("OK: 64-hexagram catalog and classic Mei Hua vectors verified.")
    return 1 if errors else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="meihua",
        description="Deterministic Mei Hua Yi Shu CLI & MCP Server",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_time = sub.add_parser("time", help="Cast a time-based hexagram")
    p_time.add_argument("--timestamp", help="ISO-8601 timestamp (defaults to now)")
    p_time.add_argument("--tzid", default="Asia/Taipei", help="IANA timezone ID")
    p_time.add_argument("--year-boundary", default="lunar_new_year", choices=["lunar_new_year", "lichun"])
    p_time.add_argument("--day-boundary", default="civil_midnight", choices=["civil_midnight", "zi_hour_rollover"])
    p_time.add_argument("--question", default="", help="Optional question context")
    p_time.add_argument("--rule", action="store_true", help="Include rule-based interpretation")
    p_time.add_argument("--json", action="store_true", help="Emit JSON")
    p_time.set_defaults(func=_cmd_time)

    p_num = sub.add_parser("number", help="Cast a number-based hexagram")
    p_num.add_argument("--upper", type=int, required=True, help="Positive upper seed")
    p_num.add_argument("--lower", type=int, required=True, help="Positive lower seed")
    p_num.add_argument("--moving", type=int, default=None, help="Optional positive moving seed")
    p_num.add_argument("--method", default="number", help="Method label in rule_trace")
    p_num.add_argument("--question", default="", help="Optional question context")
    p_num.add_argument("--rule", action="store_true", help="Include rule-based interpretation")
    p_num.add_argument("--json", action="store_true", help="Emit JSON")
    p_num.set_defaults(func=_cmd_number)

    p_hex = sub.add_parser("hexagram", help="Look up one of the 64 King Wen hexagrams")
    p_hex.add_argument("index", type=int, help="King Wen index 1..64")
    p_hex.add_argument("--json", action="store_true", help="Emit JSON")
    p_hex.set_defaults(func=_cmd_hexagram)

    p_lost = sub.add_parser("lost-item", help="Cast a lost-item spatial heuristic hexagram")
    p_lost.add_argument("--item", default="", help="Item name")
    p_lost.add_argument("--method", default="one_number", choices=["meihua_time", "one_number", "two_numbers"])
    p_lost.add_argument("--numbers", nargs="*", type=int, default=[], help="Seed numbers")
    p_lost.add_argument("--timestamp", default=None, help="Optional ISO timestamp")
    p_lost.add_argument("--tzid", default="Asia/Taipei", help="IANA timezone ID")
    p_lost.add_argument("--last-seen", default="", help="Last seen location")
    p_lost.add_argument("--theft", default="unspecified", choices=["unspecified", "no", "yes"])
    p_lost.add_argument("--json", action="store_true", help="Emit JSON")
    p_lost.set_defaults(func=_cmd_lost_item)

    p_life = sub.add_parser("life-number", help="Compute life number archetype")
    p_life.add_argument("digits", help="Digits (e.g. 19950102)")
    p_life.add_argument("--json", action="store_true", help="Emit JSON")
    p_life.set_defaults(func=_cmd_life_number)

    p_cal = sub.add_parser("calendar", help="Normalize civil timestamp to lunar/branch chronology")
    p_cal.add_argument("timestamp", help="ISO-8601 timestamp")
    p_cal.add_argument("--tzid", default="Asia/Taipei")
    p_cal.add_argument("--fold", type=int, default=0, choices=[0, 1])
    p_cal.add_argument("--year-boundary", default="lunar_new_year", choices=["lunar_new_year", "lichun"])
    p_cal.add_argument("--day-boundary", default="civil_midnight", choices=["civil_midnight", "zi_hour_rollover"])
    p_cal.add_argument("--json", action="store_true")
    p_cal.set_defaults(func=_cmd_calendar)

    p_verify = sub.add_parser("verify", help="Verify 64-hexagram catalog and classic vectors")
    p_verify.add_argument("--json", action="store_true")
    p_verify.set_defaults(func=_cmd_verify)

    p_mcp = sub.add_parser("mcp", help="Run zero-dependency stdio MCP server for AI coding agents")
    p_mcp.set_defaults(func=lambda _args: run_stdio_server())
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
