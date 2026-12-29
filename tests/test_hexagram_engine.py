import pytest

from meihua_yishu.engine import (
    HEXAGRAM_ENGLISH_NAMES,
    HEXAGRAM_PAIRS,
    calculate_number_hexagram,
    calculate_time_hexagram,
    format_hexagram_diagram,
    hexagram_by_index,
    lines_from_pair,
    mod1to6,
    mod1to8,
    pair_from_lines,
    validate_hexagram_catalog,
)


def test_mod_helpers_never_return_zero():
    assert mod1to8(8) == 8
    assert mod1to8(16) == 8
    assert mod1to6(6) == 6
    assert mod1to6(12) == 6


def test_all_64_hexagrams_have_verified_line_roundtrip_and_bilingual_names():
    assert validate_hexagram_catalog() == []
    assert len(HEXAGRAM_ENGLISH_NAMES) == 64
    for upper_lower in HEXAGRAM_PAIRS:
        lines = lines_from_pair(*upper_lower)
        assert len(lines) == 6
        assert pair_from_lines(lines) == upper_lower
    ge = hexagram_by_index(49)
    assert ge["name"] == "澤火革"
    assert ge["pinyin"] == "Ge"
    assert "Revolution" in ge["english_name"]


def test_guan_mei_classic_vector():
    result = calculate_time_hexagram(5, 12, 17, 9)
    assert result["base_hexagram"]["name"] == "澤火革"
    assert result["moving_line"] == 1
    assert result["changed_hexagram"]["name"] == "澤山咸"
    assert result["mutual_pair"]["upper_name"] == "乾"
    assert result["mutual_pair"]["lower_name"] == "巽"
    assert result["wrong_hexagram"]["name"] == "山水蒙"
    assert result["zong_hexagram"]["name"] == "火風鼎"


def test_mudan_classic_vector():
    result = calculate_time_hexagram(6, 3, 16, 4)
    assert result["base_hexagram"]["name"] == "天風姤"
    assert result["moving_line"] == 5
    assert result["changed_hexagram"]["name"] == "火風鼎"
    assert result["mutual_hexagram"]["name"] == "乾為天"
    assert result["wrong_hexagram"]["name"] == "地雷復"
    assert result["zong_hexagram"]["name"] == "澤天夬"


def test_divisible_remainders_and_derived_hexagrams():
    result = calculate_time_hexagram(1, 1, 6, 4)
    assert result["base_hexagram"]["name"] == "地雷復"
    assert result["moving_line"] == 6
    assert result["changed_hexagram"]["name"] == "山雷頤"
    assert result["mutual_hexagram"]["name"] == "坤為地"
    assert result["wrong_hexagram"]["name"] == "天風姤"
    assert result["zong_hexagram"]["name"] == "山地剝"


def test_pure_qian_uses_changed_hexagram_for_mutual():
    result = calculate_time_hexagram(1, 1, 7, 8)
    assert result["base_hexagram"]["name"] == "乾為天"
    assert result["moving_line"] == 5
    assert result["changed_hexagram"]["name"] == "火天大有"
    assert result["mutual_hexagram"]["name"] == "澤天夬"
    assert result["mutual_pair"]["special_rule_applied"] is True
    assert result["wrong_hexagram"]["name"] == "坤為地"
    assert result["zong_hexagram"]["name"] == "乾為天"


def test_calculate_number_and_validation_errors():
    res = calculate_number_hexagram(17, 23)
    assert res["upper_trigram_num"] == 1
    assert res["lower_trigram_num"] == 7
    assert res["moving_line"] == 4
    diagram = format_hexagram_diagram(res["base_hexagram"], moving_line=4)
    assert "◀" in diagram
    assert "天山遯" in diagram

    with pytest.raises(ValueError):
        calculate_time_hexagram(0, 1, 1, 1)
    with pytest.raises(ValueError):
        calculate_number_hexagram(0, 3)
    with pytest.raises(ValueError):
        hexagram_by_index(65)
