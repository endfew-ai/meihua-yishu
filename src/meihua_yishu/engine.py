"""Deterministic Mei Hua Yi Shu (Plum Blossom Numerology) core engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

ALGORITHM_VERSION = "mhys-time-v1"
NUMERIC_ALGORITHM_VERSION = "mhys-number-v1"


@dataclass(frozen=True)
class Trigram:
    """Eight-trigram (Bagua) metadata with binary line pattern (bottom-to-top)."""

    num: int
    name: str
    symbol: str
    lines: tuple[int, int, int]
    pinyin: str
    english_name: str
    element: str


TRIGRAMS: dict[int, Trigram] = {
    1: Trigram(1, "乾", "☰", (1, 1, 1), "Qian", "Heaven", "金"),
    2: Trigram(2, "兌", "☱", (1, 1, 0), "Dui", "Lake", "金"),
    3: Trigram(3, "離", "☲", (1, 0, 1), "Li", "Fire", "火"),
    4: Trigram(4, "震", "☳", (1, 0, 0), "Zhen", "Thunder", "木"),
    5: Trigram(5, "巽", "☴", (0, 1, 1), "Xun", "Wind", "木"),
    6: Trigram(6, "坎", "☵", (0, 1, 0), "Kan", "Water", "水"),
    7: Trigram(7, "艮", "☶", (0, 0, 1), "Gen", "Mountain", "土"),
    8: Trigram(8, "坤", "☷", (0, 0, 0), "Kun", "Earth", "土"),
}

LINES_TO_TRIGRAM: dict[tuple[int, int, int], Trigram] = {
    trigram.lines: trigram for trigram in TRIGRAMS.values()
}

HEXAGRAM_ENGLISH_NAMES: dict[int, tuple[str, str]] = {
    1: ("Qian", "The Creative"),
    2: ("Kun", "The Receptive"),
    3: ("Zhun", "Difficulty at the Beginning"),
    4: ("Meng", "Youthful Folly"),
    5: ("Xu", "Waiting (Nourishment)"),
    6: ("Song", "Conflict"),
    7: ("Shi", "The Army"),
    8: ("Bi", "Holding Together"),
    9: ("Xiao Chu", "The Taming Power of the Small"),
    10: ("Lu", "Treading (Conduct)"),
    11: ("Tai", "Peace"),
    12: ("Pi", "Standstill (Stagnation)"),
    13: ("Tong Ren", "Fellowship"),
    14: ("Da You", "Possession in Great Measure"),
    15: ("Qian", "Modesty"),
    16: ("Yu", "Enthusiasm"),
    17: ("Sui", "Following"),
    18: ("Gu", "Work on What Has Been Spoiled"),
    19: ("Lin", "Approach"),
    20: ("Guan", "Contemplation (View)"),
    21: ("Shi He", "Biting Through"),
    22: ("Bi", "Grace"),
    23: ("Bo", "Splitting Apart"),
    24: ("Fu", "Return (The Turning Point)"),
    25: ("Wu Wang", "Innocence"),
    26: ("Da Chu", "The Taming Power of the Great"),
    27: ("Yi", "Nourishment"),
    28: ("Da Guo", "Preponderance of the Great"),
    29: ("Kan", "The Abysmal (Water)"),
    30: ("Li", "The Clinging (Fire)"),
    31: ("Xian", "Influence (Wooing)"),
    32: ("Heng", "Duration"),
    33: ("Dun", "Retreat"),
    34: ("Da Zhuang", "The Power of the Great"),
    35: ("Jin", "Progress"),
    36: ("Ming Yi", "Darkening of the Light"),
    37: ("Jia Ren", "The Family"),
    38: ("Kui", "Opposition"),
    39: ("Jian", "Obstruction"),
    40: ("Xie", "Deliverance"),
    41: ("Sun", "Decrease"),
    42: ("Yi", "Increase"),
    43: ("Guai", "Break-through (Resoluteness)"),
    44: ("Gou", "Coming to Meet"),
    45: ("Cui", "Gathering Together"),
    46: ("Sheng", "Pushing Upward"),
    47: ("Kun", "Oppression (Exhaustion)"),
    48: ("Jing", "The Well"),
    49: ("Ge", "Revolution (Molting)"),
    50: ("Ding", "The Cauldron"),
    51: ("Zhen", "The Arousing (Thunder)"),
    52: ("Gen", "Keeping Still (Mountain)"),
    53: ("Jian", "Development (Gradual Progress)"),
    54: ("Gui Mei", "The Marrying Maiden"),
    55: ("Feng", "Abundance (Fullness)"),
    56: ("Lu", "The Wanderer"),
    57: ("Xun", "The Gentle (Wind)"),
    58: ("Dui", "The Joyous (Lake)"),
    59: ("Huan", "Dispersion"),
    60: ("Jie", "Limitation"),
    61: ("Zhong Fu", "Inner Truth"),
    62: ("Xiao Guo", "Preponderance of the Small"),
    63: ("Ji Ji", "After Completion"),
    64: ("Wei Ji", "Before Completion"),
}

HEXAGRAM_PAIRS: dict[tuple[int, int], tuple[int, str, str]] = {
    (1, 1): (1, "乾為天", "䷀"),
    (8, 8): (2, "坤為地", "䷁"),
    (6, 4): (3, "水雷屯", "䷂"),
    (7, 6): (4, "山水蒙", "䷃"),
    (6, 1): (5, "水天需", "䷄"),
    (1, 6): (6, "天水訟", "䷅"),
    (8, 6): (7, "地水師", "䷆"),
    (6, 8): (8, "水地比", "䷇"),
    (5, 1): (9, "風天小畜", "䷈"),
    (1, 2): (10, "天澤履", "䷉"),
    (8, 1): (11, "地天泰", "䷊"),
    (1, 8): (12, "天地否", "䷋"),
    (1, 3): (13, "天火同人", "䷌"),
    (3, 1): (14, "火天大有", "䷍"),
    (8, 7): (15, "地山謙", "䷎"),
    (4, 8): (16, "雷地豫", "䷏"),
    (2, 4): (17, "澤雷隨", "䷐"),
    (7, 5): (18, "山風蠱", "䷑"),
    (8, 2): (19, "地澤臨", "䷒"),
    (5, 8): (20, "風地觀", "䷓"),
    (3, 4): (21, "火雷噬嗑", "䷔"),
    (7, 3): (22, "山火賁", "䷕"),
    (7, 8): (23, "山地剝", "䷖"),
    (8, 4): (24, "地雷復", "䷗"),
    (1, 4): (25, "天雷無妄", "䷘"),
    (7, 1): (26, "山天大畜", "䷙"),
    (7, 4): (27, "山雷頤", "䷚"),
    (2, 5): (28, "澤風大過", "䷛"),
    (6, 6): (29, "坎為水", "䷜"),
    (3, 3): (30, "離為火", "䷝"),
    (2, 7): (31, "澤山咸", "䷞"),
    (4, 5): (32, "雷風恆", "䷟"),
    (1, 7): (33, "天山遯", "䷠"),
    (4, 1): (34, "雷天大壯", "䷡"),
    (3, 8): (35, "火地晉", "䷢"),
    (8, 3): (36, "地火明夷", "䷣"),
    (5, 3): (37, "風火家人", "䷤"),
    (3, 2): (38, "火澤睽", "䷥"),
    (6, 7): (39, "水山蹇", "䷦"),
    (4, 6): (40, "雷水解", "䷧"),
    (7, 2): (41, "山澤損", "䷨"),
    (5, 4): (42, "風雷益", "䷩"),
    (2, 1): (43, "澤天夬", "䷪"),
    (1, 5): (44, "天風姤", "䷫"),
    (2, 8): (45, "澤地萃", "䷬"),
    (8, 5): (46, "地風升", "䷭"),
    (2, 6): (47, "澤水困", "䷮"),
    (6, 5): (48, "水風井", "䷯"),
    (2, 3): (49, "澤火革", "䷰"),
    (3, 5): (50, "火風鼎", "䷱"),
    (4, 4): (51, "震為雷", "䷲"),
    (7, 7): (52, "艮為山", "䷳"),
    (5, 7): (53, "風山漸", "䷴"),
    (4, 2): (54, "雷澤歸妹", "䷵"),
    (4, 3): (55, "雷火豐", "䷶"),
    (3, 7): (56, "火山旅", "䷷"),
    (5, 5): (57, "巽為風", "䷸"),
    (2, 2): (58, "兌為澤", "䷹"),
    (5, 6): (59, "風水渙", "䷺"),
    (6, 2): (60, "水澤節", "䷻"),
    (5, 2): (61, "風澤中孚", "䷼"),
    (4, 7): (62, "雷山小過", "䷽"),
    (6, 3): (63, "水火既濟", "䷾"),
    (3, 6): (64, "火水未濟", "䷿"),
}

HEXAGRAM_BY_INDEX: dict[int, tuple[tuple[int, int], str, str]] = {
    value[0]: (pair, value[1], value[2]) for pair, value in HEXAGRAM_PAIRS.items()
}


def validate_hexagram_catalog() -> list[str]:
    """Validate structural integrity of all 64 hexagrams and English names."""
    errors: list[str] = []
    if len(HEXAGRAM_PAIRS) != 64:
        errors.append(f"HEXAGRAM_PAIRS must contain 64 entries, got {len(HEXAGRAM_PAIRS)}")
    if len(HEXAGRAM_BY_INDEX) != 64:
        errors.append(f"HEXAGRAM_BY_INDEX must contain 64 unique indexes, got {len(HEXAGRAM_BY_INDEX)}")
    if len(HEXAGRAM_ENGLISH_NAMES) != 64:
        errors.append(
            f"HEXAGRAM_ENGLISH_NAMES must contain 64 entries, got {len(HEXAGRAM_ENGLISH_NAMES)}"
        )

    seen_pairs: set[tuple[int, int]] = set()
    seen_indexes: set[int] = set()
    for pair, (index, name, symbol) in HEXAGRAM_PAIRS.items():
        upper_num, lower_num = pair
        if pair in seen_pairs:
            errors.append(f"duplicate pair: {pair}")
        seen_pairs.add(pair)
        if index in seen_indexes:
            errors.append(f"duplicate King Wen index: {index}")
        seen_indexes.add(index)
        if index not in HEXAGRAM_ENGLISH_NAMES:
            errors.append(f"missing English metadata for King Wen index {index}")
        if upper_num not in TRIGRAMS or lower_num not in TRIGRAMS:
            errors.append(f"{name} has invalid trigram pair: {pair}")
            continue
        lines = lines_from_pair(upper_num, lower_num)
        roundtrip_pair = pair_from_lines(lines)
        if roundtrip_pair != pair:
            errors.append(f"{name} line roundtrip mismatch: {pair} -> {roundtrip_pair}")
        if len(lines) != 6 or any(line not in {0, 1} for line in lines):
            errors.append(f"{name} has invalid six-line pattern: {lines}")
        if not symbol:
            errors.append(f"{name} is missing unicode symbol")
    return errors


def mod1to_n(value: int, n: int) -> int:
    """Map an integer to 1..n without zero remainder."""
    if n <= 0:
        raise ValueError("n must be positive")
    return ((value - 1) % n) + 1


def mod1to8(value: int) -> int:
    """Map an integer to trigram number 1..8."""
    return mod1to_n(value, 8)


def mod1to6(value: int) -> int:
    """Map an integer to moving line index 1..6."""
    return mod1to_n(value, 6)


def trigram_from_lines(lines: tuple[int, int, int]) -> Trigram:
    """Resolve a 3-bit bottom-to-top tuple to a Trigram."""
    try:
        return LINES_TO_TRIGRAM[lines]
    except KeyError as exc:
        raise ValueError(f"unknown trigram lines: {lines}") from exc


def lines_from_pair(upper_num: int, lower_num: int) -> tuple[int, int, int, int, int, int]:
    """Build 6-line tuple (bottom line 1 to top line 6) from upper and lower trigrams."""
    if upper_num not in TRIGRAMS or lower_num not in TRIGRAMS:
        raise ValueError(f"invalid trigram numbers: upper={upper_num}, lower={lower_num}")
    return TRIGRAMS[lower_num].lines + TRIGRAMS[upper_num].lines


def pair_from_lines(lines: tuple[int, int, int, int, int, int]) -> tuple[int, int]:
    """Extract (upper_num, lower_num) from a 6-line tuple."""
    if len(lines) != 6:
        raise ValueError(f"expected 6 lines, got {len(lines)}")
    lower = trigram_from_lines((lines[0], lines[1], lines[2]))
    upper = trigram_from_lines((lines[3], lines[4], lines[5]))
    return upper.num, lower.num


def hexagram_from_pair(upper_num: int, lower_num: int) -> dict[str, Any]:
    """Return full structured metadata for a hexagram given (upper_num, lower_num)."""
    try:
        index, name, symbol = HEXAGRAM_PAIRS[(upper_num, lower_num)]
    except KeyError as exc:
        raise ValueError(f"unknown hexagram pair: upper={upper_num}, lower={lower_num}") from exc
    pinyin, english_name = HEXAGRAM_ENGLISH_NAMES[index]
    upper_trigram = TRIGRAMS[upper_num]
    lower_trigram = TRIGRAMS[lower_num]
    return {
        "index": index,
        "name": name,
        "pinyin": pinyin,
        "english_name": english_name,
        "symbol": symbol,
        "upper_num": upper_num,
        "upper_name": upper_trigram.name,
        "upper_en": upper_trigram.english_name,
        "lower_num": lower_num,
        "lower_name": lower_trigram.name,
        "lower_en": lower_trigram.english_name,
        "lines": list(lines_from_pair(upper_num, lower_num)),
    }


def hexagram_by_index(index: int) -> dict[str, Any]:
    """Return full structured metadata for a hexagram given King Wen index 1..64."""
    if index not in HEXAGRAM_BY_INDEX:
        raise ValueError(f"hexagram index must be 1..64, got {index}")
    pair, _, _ = HEXAGRAM_BY_INDEX[index]
    return hexagram_from_pair(pair[0], pair[1])


def flip_moving_line(
    lines: tuple[int, int, int, int, int, int],
    moving_line: int,
) -> tuple[int, int, int, int, int, int]:
    """Invert the moving line (1-indexed from bottom) to derive the changed hexagram."""
    if moving_line < 1 or moving_line > 6:
        raise ValueError("moving_line must be 1..6")
    changed = list(lines)
    idx = moving_line - 1
    changed[idx] = 0 if changed[idx] else 1
    return (changed[0], changed[1], changed[2], changed[3], changed[4], changed[5])


def mutual_pair(lines: tuple[int, int, int, int, int, int]) -> tuple[int, int]:
    """Derive mutual hexagram trigrams (lines 2..4 lower, lines 3..5 upper)."""
    lower = trigram_from_lines((lines[1], lines[2], lines[3]))
    upper = trigram_from_lines((lines[2], lines[3], lines[4]))
    return upper.num, lower.num


def body_use(upper_num: int, lower_num: int, moving_line: int) -> dict[str, Any]:
    """Determine Body (體) and Use (用) trigrams based on moving line position."""
    if moving_line < 1 or moving_line > 6:
        raise ValueError("moving_line must be 1..6")
    if moving_line <= 3:
        body_num, use_num = upper_num, lower_num
        policy = "moving_in_lower=>upper_is_body"
    else:
        body_num, use_num = lower_num, upper_num
        policy = "moving_in_upper=>lower_is_body"
    return {
        "policy": policy,
        "body_trigram_num": body_num,
        "body_trigram": TRIGRAMS[body_num].name,
        "body_trigram_en": TRIGRAMS[body_num].english_name,
        "use_trigram_num": use_num,
        "use_trigram": TRIGRAMS[use_num].name,
        "use_trigram_en": TRIGRAMS[use_num].english_name,
    }


def derive_hexagram_set(
    upper_num: int,
    lower_num: int,
    moving_line: int,
    *,
    algorithm_version: str,
    input_numbers: dict[str, Any],
    rule_trace: list[str],
) -> dict[str, Any]:
    """Compute base, changed, mutual, wrong, zong hexagrams, body/use, and rule trace."""
    base_lines = lines_from_pair(upper_num, lower_num)
    changed_lines = flip_moving_line(base_lines, moving_line)
    changed_upper, changed_lower = pair_from_lines(changed_lines)

    special_mutual = upper_num == lower_num and upper_num in {1, 8}
    mutual_source_lines = changed_lines if special_mutual else base_lines
    mutual_upper, mutual_lower = mutual_pair(mutual_source_lines)

    wrong_lines = (
        0 if base_lines[0] else 1,
        0 if base_lines[1] else 1,
        0 if base_lines[2] else 1,
        0 if base_lines[3] else 1,
        0 if base_lines[4] else 1,
        0 if base_lines[5] else 1,
    )
    wrong_upper, wrong_lower = pair_from_lines(wrong_lines)
    zong_lines = (
        base_lines[5],
        base_lines[4],
        base_lines[3],
        base_lines[2],
        base_lines[1],
        base_lines[0],
    )
    zong_upper, zong_lower = pair_from_lines(zong_lines)

    return {
        "algorithm_version": algorithm_version,
        "input_numbers": input_numbers,
        "upper_trigram_num": upper_num,
        "lower_trigram_num": lower_num,
        "moving_line": moving_line,
        "base_hexagram": hexagram_from_pair(upper_num, lower_num),
        "changed_hexagram": hexagram_from_pair(changed_upper, changed_lower),
        "mutual_hexagram": hexagram_from_pair(mutual_upper, mutual_lower),
        "mutual_pair": {
            "upper_num": mutual_upper,
            "upper_name": TRIGRAMS[mutual_upper].name,
            "lower_num": mutual_lower,
            "lower_name": TRIGRAMS[mutual_lower].name,
            "special_rule_applied": special_mutual,
        },
        "wrong_hexagram": hexagram_from_pair(wrong_upper, wrong_lower),
        "zong_hexagram": hexagram_from_pair(zong_upper, zong_lower),
        "body_use": body_use(upper_num, lower_num, moving_line),
        "rule_trace": [
            *rule_trace,
            "changed_hexagram = flip moving line from base hexagram",
            (
                "mutual_hexagram = use changed hexagram for pure qian/kun"
                if special_mutual
                else "mutual_hexagram = lines 2-4 lower, 3-5 upper from base hexagram"
            ),
            "wrong_hexagram = invert all six lines",
            "zong_hexagram = reverse all six lines",
        ],
    }


def calculate_number_hexagram(
    upper_seed: int,
    lower_seed: int,
    moving_seed: int | None = None,
    *,
    method_label: str = "number",
    algorithm_version: str = NUMERIC_ALGORITHM_VERSION,
) -> dict[str, Any]:
    """Cast a hexagram from explicit numeric seeds."""
    if upper_seed <= 0 or lower_seed <= 0:
        raise ValueError("upper_seed and lower_seed must be positive")
    moving_total = moving_seed if moving_seed is not None else upper_seed + lower_seed
    if moving_total <= 0:
        raise ValueError("moving_seed must be positive")
    upper_num = mod1to8(upper_seed)
    lower_num = mod1to8(lower_seed)
    moving_line = mod1to6(moving_total)
    return derive_hexagram_set(
        upper_num,
        lower_num,
        moving_line,
        algorithm_version=algorithm_version,
        input_numbers={
            "method_label": method_label,
            "upper_seed": upper_seed,
            "lower_seed": lower_seed,
            "moving_seed": moving_total,
        },
        rule_trace=[
            f"{method_label}: upper = mod1to8({upper_seed}) = {upper_num}",
            f"{method_label}: lower = mod1to8({lower_seed}) = {lower_num}",
            f"{method_label}: moving = mod1to6({moving_total}) = {moving_line}",
        ],
    )


def calculate_time_hexagram(
    year_num: int,
    month_num: int,
    day_num: int,
    hour_num: int,
    *,
    algorithm_version: str = ALGORITHM_VERSION,
) -> dict[str, Any]:
    """Cast a hexagram using the Mei Hua Yi Shu Year-Month-Day-Hour formula."""
    for label, value in (
        ("year_num", year_num),
        ("month_num", month_num),
        ("day_num", day_num),
        ("hour_num", hour_num),
    ):
        if value <= 0:
            raise ValueError(f"{label} must be positive")

    base_sum = year_num + month_num + day_num
    total_sum = base_sum + hour_num
    upper_num = mod1to8(base_sum)
    lower_num = mod1to8(total_sum)
    moving_line = mod1to6(total_sum)

    return derive_hexagram_set(
        upper_num,
        lower_num,
        moving_line,
        algorithm_version=algorithm_version,
        input_numbers={
            "year_num": year_num,
            "month_num": month_num,
            "day_num": day_num,
            "hour_num": hour_num,
            "base_sum": base_sum,
            "total_sum": total_sum,
        },
        rule_trace=[
            f"upper = mod1to8({year_num}+{month_num}+{day_num}) = {upper_num}",
            f"lower = mod1to8({year_num}+{month_num}+{day_num}+{hour_num}) = {lower_num}",
            f"moving = mod1to6({total_sum}) = {moving_line}",
        ],
    )


def format_hexagram_diagram(
    hexagram: dict[str, Any],
    *,
    moving_line: int | None = None,
) -> str:
    """Render a six-line Unicode terminal diagram from top (line 6) to bottom (line 1)."""
    lines = hexagram.get("lines", [])
    rows: list[str] = []
    for idx in range(len(lines) - 1, -1, -1):
        line_no = idx + 1
        glyph = "━━━━━━━" if lines[idx] else "━━   ━━"
        marker = " ◀" if moving_line == line_no else ""
        rows.append(f"  {line_no} {glyph}{marker}")
    title = (
        f"{hexagram.get('symbol', '')} #{hexagram.get('index')} "
        f"{hexagram.get('name')} ({hexagram.get('pinyin', '')} · {hexagram.get('english_name', '')})"
    )
    return "\n".join([title, *rows])
