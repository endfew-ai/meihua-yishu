from meihua_yishu.engine import calculate_time_hexagram
from meihua_yishu.knowledge import (
    analyze_lost_item,
    calculate_life_number,
    hexagram_knowledge,
    hexagram_theme,
    relation_between,
)
from meihua_yishu.rules import (
    build_rule_interpretation_from_result,
    confidence_profile,
    reading_priority_for_single_moving_line,
)


def test_all_64_knowledge_and_theme_entries_complete():
    for idx in range(1, 65):
        k = hexagram_knowledge(idx)
        t = hexagram_theme(idx)
        assert k["king_wen_no"] == idx
        assert k["gist_summary"]
        assert len(k["recommended_actions"]) >= 2
        assert t["name"]
        assert t["theme"]


def test_five_phase_relations_cover_all_five_modes():
    assert relation_between("金", "金")[0] == "比和"
    assert relation_between("金", "水")[0] == "體生用"
    assert relation_between("水", "金")[0] == "用生體"
    assert relation_between("金", "木")[0] == "體剋用"
    assert relation_between("木", "金")[0] == "用剋體"
    assert relation_between("", "金")[0] == "未定"


def test_unified_rule_reading_matches_both_api_and_ui_contracts():
    result = calculate_time_hexagram(5, 12, 17, 9)
    reading = build_rule_interpretation_from_result(
        result,
        question="測試",
        method="time",
        repeated_count=2,
    )
    interp = reading["interpretation"]
    priority = interp["reading_priority"]
    assert priority["policy"] == "single_moving_line_v1"
    assert priority["label"] == "一爻動讀法"
    assert len(priority["steps"]) >= 3
    assert priority["main_text"]

    conf = interp["confidence"]
    assert conf["level"] == "reduced"
    assert conf["repeated_question_count_before_this_session"] == 2
    assert conf["score"] == 0.58
    assert conf["note"]

    assert confidence_profile(0, "time")["level"] == "normal"
    assert reading_priority_for_single_moving_line(3)["label"] == "一爻動讀法"


def test_lost_item_two_numbers_and_theft_warning():
    lost = analyze_lost_item(
        item_name="鑰匙",
        method="two_numbers",
        numbers=[5, 9],
        last_seen_context="玄關",
        theft_suspected="yes",
    )
    info = lost["lost_item_interpretation"]
    assert info["engine"] == "meihua-lost-item-v1"
    assert info["search_actions"]
    assert any("懷疑被拿走" in w for w in info["warnings"])


def test_life_number_reduction():
    life = calculate_life_number("1995-01-02")
    assert life["life_number"] == 9
    assert life["digit_sum"] == 27
    assert life["archetype"]["title"] == "夢想與服務"
