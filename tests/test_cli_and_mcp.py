import io
import json

from meihua_yishu.cli import main
from meihua_yishu.mcp_server import handle_rpc_message, run_stdio_server


def test_cli_verify_and_json_commands(capsys):
    assert main(["verify", "--json"]) == 0
    verify_out = json.loads(capsys.readouterr().out)
    assert verify_out["ok"] is True

    assert main(["time", "--timestamp", "2026-05-11T22:30:00+08:00", "--rule", "--json"]) == 0
    time_out = json.loads(capsys.readouterr().out)
    assert time_out["hexagram_result"]["base_hexagram"]["index"] in range(1, 65)
    assert "rule_interpretation" in time_out

    assert main(["number", "--upper", "5", "--lower", "12", "--moving", "1", "--json"]) == 0
    num_out = json.loads(capsys.readouterr().out)
    assert num_out["hexagram_result"]["moving_line"] == 1

    assert main(["hexagram", "49", "--json"]) == 0
    hex_out = json.loads(capsys.readouterr().out)
    assert hex_out["name"] == "澤火革"
    assert hex_out["knowledge_profile"]["chapter_group"] == "下經"

    assert main(["lost-item", "--item", "耳機", "--numbers", "14", "--json"]) == 0
    lost_out = json.loads(capsys.readouterr().out)
    assert lost_out["lost_item_interpretation"]["item_name"] == "耳機"

    assert main(["life-number", "19950102", "--json"]) == 0
    life_out = json.loads(capsys.readouterr().out)
    assert life_out["life_number"] == 9

    assert main(["calendar", "2025-01-31T10:00:00+08:00", "--year-boundary", "lichun", "--json"]) == 0
    cal_out = json.loads(capsys.readouterr().out)
    assert cal_out["derived_chronology"]["lunar_year"] == 2024


def test_mcp_stdio_protocol_and_all_tools():
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "cast_time_hexagram", "arguments": {"year_num": 5, "month_num": 12, "day_num": 17, "hour_num": 9}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "cast_number_hexagram", "arguments": {"upper_seed": 17, "lower_seed": 23}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "lookup_hexagram", "arguments": {"index": 49}},
        },
        {
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {"name": "analyze_lost_item", "arguments": {"item_name": "鑰匙", "numbers": [14]}},
        },
        {
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {"name": "calculate_life_number", "arguments": {"code": "19950102"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 8,
            "method": "tools/call",
            "params": {"name": "normalize_chinese_calendar", "arguments": {"timestamp": "2026-05-11T22:30:00+08:00"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 9,
            "method": "tools/call",
            "params": {"name": "nonexistent_tool", "arguments": {}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    assert run_stdio_server(stdin=stdin, stdout=stdout) == 0

    responses = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(responses) == 9
    assert responses[0]["result"]["serverInfo"]["name"] == "meihua-yishu"
    assert len(responses[1]["result"]["tools"]) == 6

    cast_time = json.loads(responses[2]["result"]["content"][0]["text"])
    assert cast_time["hexagram_result"]["base_hexagram"]["name"] == "澤火革"
    assert responses[8]["result"]["isError"] is True
    assert handle_rpc_message({"jsonrpc": "2.0", "id": 99, "method": "unknown/method"})["error"]["code"] == -32601
