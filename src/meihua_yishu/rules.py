"""Unified deterministic rule engine for structured Mei Hua Yi Shu interpretation."""

from __future__ import annotations

from typing import Any

from meihua_yishu.knowledge import (
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEXAGRAM_INTERPRETATION,
    TRIGRAM_ELEMENTS,
    hexagram_theme,
    relation_between,
)

SOURCE_LAYER_WEIGHTS: list[dict[str, Any]] = [
    {
        "key": "jingwen",
        "label": "經文層",
        "weight": 0.40,
        "description": "卦辭與爻辭是第一依據，先看本卦、動爻與之卦。",
    },
    {
        "key": "ten_wings",
        "label": "十翼層",
        "weight": 0.25,
        "description": "彖、象、文言、繫辭用來補足卦義、德行與時位。",
    },
    {
        "key": "commentary",
        "label": "注疏層",
        "weight": 0.20,
        "description": "王弼、孔疏、程朱等注解提供義理與讀法參考。",
    },
    {
        "key": "school_rules",
        "label": "梅花規則層",
        "weight": 0.10,
        "description": "體用、互卦、錯卦、綜卦用來補充事件結構。",
    },
    {
        "key": "external_omens",
        "label": "外應層",
        "weight": 0.05,
        "description": "外應只能做輔助提示，不可改動 deterministic 卦象。",
    },
]

METHOD_BOUNDARIES: dict[str, dict[str, Any]] = {
    "time": {
        "label": "梅花時間卦",
        "allowed": ["年月日時起卦", "本卦/變卦/互卦/錯卦/綜卦", "體用五行判讀"],
        "limits": [
            "時間卦適合看當下氣機與趨勢，不等於六爻納甲應期。",
            "若曆法、年界、子時跨日政策不同，結果可能不同。",
        ],
    },
    "object": {
        "label": "物數起卦",
        "allowed": ["以可數之物取數", "用輔助數或時數補下卦與動爻"],
        "limits": ["物數不可刻意湊數；刻意選數會降低參考價值。"],
    },
    "sound": {
        "label": "聲音起卦",
        "allowed": ["以聲數、停頓數、時數取卦"],
        "limits": ["聲音起卦重在當下觸機，不宜事後補造聲數。"],
    },
    "text": {
        "label": "字占起卦",
        "allowed": ["以字數、筆畫或觸機文字取卦"],
        "limits": ["不同筆畫流派可能有差異，MVP 以輸入數值為準。"],
    },
    "lost_item": {
        "label": "梅花失物問卦",
        "allowed": ["可否尋回", "方位與場所象意", "搜尋順序建議"],
        "limits": ["疑似盜取需另用六爻納甲插件；MVP 只給梅花象意提示。"],
    },
    "classical": {
        "label": "經傳義理基線",
        "allowed": ["本卦", "動爻", "之卦", "卦辭/爻辭/彖象/注疏"],
        "limits": [
            "不輸出梅花外應、六爻納甲或奇門局式。",
            "多動爻讀法需標示朱子系或其他 policy。",
        ],
    },
}

CORE_HEXAGRAM_TAGS: dict[int, dict[str, Any]] = {
    1: {
        "quote": "元亨，利貞",
        "tags": ["主動", "創始", "領導", "不可過亢"],
        "guidance": "乾重時位與持續精進；利於開創，但須防止過亢與躁進。",
    },
    2: {
        "quote": "地勢坤，君子以厚德載物",
        "tags": ["承載", "配合", "養成", "不可妄先"],
        "guidance": "坤重順承、資源與厚載；先穩住地基，再談擴張。",
    },
    3: {
        "quote": "利建侯",
        "tags": ["啟動摩擦", "建制", "資源未齊", "先布署"],
        "guidance": "屯是初創之難；不是不可為，而是要先立秩序、分工與資源。",
    },
    4: {
        "quote": "再三瀆，瀆則不告",
        "tags": ["訊號污染", "需導師", "需定義問題", "反覆求占降信度"],
        "guidance": "蒙提醒問題要清楚、求問要誠；同題反覆占會降低判讀信度。",
    },
    5: {
        "quote": "利涉大川",
        "tags": ["等待", "蓄勢", "條件未足", "可行但要先守"],
        "guidance": "需不是拖延，而是在險前蓄勢；先等條件成熟，再渡難關。",
    },
    6: {
        "quote": "終凶",
        "tags": ["爭端", "阻塞", "防訟", "可和解不可硬推"],
        "guidance": "訟不宜爭到底；重點在謀始、防訟、找可調停的中介或規則。",
    },
    8: {
        "quote": "原筮元永貞，無咎",
        "tags": ["結盟", "歸附", "建立信任", "遲疑不利"],
        "guidance": "比重在信任與長久承諾；先審自己是否可為共主，再談合作。",
    },
    20: {
        "quote": "盥而不薦，有孚顒若",
        "tags": ["觀察", "示範", "監測", "制度化觀看"],
        "guidance": "觀重視先觀後化；以榜樣、制度與可見行為影響局面。",
    },
    23: {
        "quote": "不利有攸往",
        "tags": ["剝落", "縮編", "止損", "保全根基"],
        "guidance": "剝是結構削弱之象；先止損、保基礎，不宜硬推擴張。",
    },
    24: {
        "quote": "七日來復",
        "tags": ["循環回升", "迴歸正軌", "低谷修復", "重啟"],
        "guidance": "復是回歸與修復；利於從低點重新建立節律。",
    },
}


def source_layer_summary() -> list[dict[str, Any]]:
    """Return weighted classical interpretation layer hierarchy."""
    return [dict(item) for item in SOURCE_LAYER_WEIGHTS]


def method_boundary_for(method: str) -> dict[str, Any]:
    """Return allowed capabilities and scope limits for a casting method."""
    return METHOD_BOUNDARIES.get(
        method,
        {
            "label": "一般易卦判讀",
            "allowed": ["卦義", "動爻", "之卦"],
            "limits": ["未指定完整流派時，只輸出保守的結構判讀。"],
        },
    )


def confidence_profile(repeated_count: int, method: str) -> dict[str, Any]:
    """Compute unified confidence profile compatible with both API clients and UI."""
    warnings: list[str] = []
    level = "normal"
    score = 0.78
    if repeated_count > 0:
        level = "reduced"
        score = 0.58
        warnings.append("同一問題已重複請卦，依《蒙》卦『再三瀆』之意，建議降低信度。")
    if method not in METHOD_BOUNDARIES:
        warnings.append("此方法尚未建立完整流派邊界，輸出僅供結構參考。")
    return {
        "level": level,
        "score": score,
        "repeated_question_count_before_this_session": repeated_count,
        "warnings": warnings,
        "note": "此分數代表規則一致度，不代表客觀命中率。",
    }


def reading_priority_for_single_moving_line(moving_line: int) -> dict[str, Any]:
    """Return canonical reading priority order for a single moving line."""
    return {
        "policy": "single_moving_line_v1",
        "label": "一爻動讀法",
        "main_text": f"本卦第 {moving_line} 爻為主讀",
        "secondary_text": "本卦主當下，變卦看趨勢，互卦看中段內情。",
        "steps": [
            "先定本卦、動爻、之卦。",
            "一爻動時，以本卦動爻爻辭與小象為優先。",
            "卦辭、彖傳、大象補足整體局勢；之卦看後續趨勢。",
            f"本案為第 {moving_line} 爻動，因此聚焦第 {moving_line} 爻所代表的階段與位置。",
        ],
    }


def core_hexagram_tags(index: int) -> dict[str, Any] | None:
    """Return curated classical tags for flagship hexagrams when available."""
    if index in CORE_HEXAGRAM_TAGS:
        return dict(CORE_HEXAGRAM_TAGS[index])
    theme = hexagram_theme(index)
    tags = theme.get("tags") or []
    if not tags:
        return None
    return {
        "quote": theme["gist_summary"],
        "tags": tags,
        "guidance": theme["guidance"],
    }


def phase_for_moving_line(moving_line: int) -> str:
    """Describe positional phase meaning for moving line 1..6."""
    phases = {
        1: "初爻動：事情剛起，重在起心動念與第一步，不宜急著放大。",
        2: "二爻動：條件逐漸成形，宜找正確位置、正確協力者。",
        3: "三爻動：內外交界，容易進退失據，先控風險再行動。",
        4: "四爻動：已接近外部舞台，宜看上方資源與制度是否支持。",
        5: "五爻動：主位顯現，決策、責任與名分是關鍵。",
        6: "上爻動：事情走到末端，宜收束、轉向或避免過度執著。",
    }
    return phases.get(moving_line, "動爻資料不足，暫不作爻位判斷。")


def build_rule_interpretation_from_result(
    result: dict[str, Any],
    *,
    question: str = "",
    method: str = "time",
    repeated_count: int = 0,
    extra_evidence: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build deterministic structured interpretation from a derived hexagram result."""
    base_index = result["base_hexagram"]["index"]
    changed_index = result["changed_hexagram"]["index"]
    mutual_index = result["mutual_hexagram"]["index"]
    body = result["body_use"]["body_trigram"]
    use = result["body_use"]["use_trigram"]
    body_element = TRIGRAM_ELEMENTS.get(body, "")
    use_element = TRIGRAM_ELEMENTS.get(use, "")
    relation, relation_note = relation_between(body_element, use_element)
    moving_line = result["moving_line"]

    facts = {
        "question": question,
        "base_hexagram": result["base_hexagram"]["name"],
        "changed_hexagram": result["changed_hexagram"]["name"],
        "mutual_hexagram": result["mutual_hexagram"]["name"],
        "wrong_hexagram": result["wrong_hexagram"]["name"],
        "zong_hexagram": result["zong_hexagram"]["name"],
        "moving_line": moving_line,
        "body_trigram": body,
        "use_trigram": use,
        "body_element": body_element,
        "use_element": use_element,
        "body_use_relation": relation,
    }

    base_theme = hexagram_theme(base_index)
    changed_theme = hexagram_theme(changed_index)
    mutual_theme = hexagram_theme(mutual_index)

    evidence: list[dict[str, Any]] = []
    if base_index in HEXAGRAM_INTERPRETATION:
        name, theme, guidance = HEXAGRAM_INTERPRETATION[base_index]
        evidence.append(
            {
                "source": "系統六十四卦知識庫",
                "scope": "hexagram_theme",
                "title": f"{name}：{theme}",
                "text": guidance,
            }
        )
    if extra_evidence:
        evidence.extend(extra_evidence)
    evidence.append(
        {
            "source": "梅花易數系統規則層",
            "scope": "interpretation_method",
            "title": "分層解卦權重",
            "text": "先看經文與動爻，再疊加體用、互卦、變卦與實務建議。",
        }
    )

    confidence = confidence_profile(repeated_count, method)
    method_boundary = method_boundary_for(method)
    reading_priority = reading_priority_for_single_moving_line(moving_line)
    classical_tags = core_hexagram_tags(base_index)

    interpretation: dict[str, Any] = {
        "summary": (
            f"本卦為「{facts['base_hexagram']}」，之卦為「{facts['changed_hexagram']}」，"
            f"第 {moving_line} 爻動。體卦為 {body}（{body_element}），用卦為 {use}（{use_element}），"
            f"體用關係為「{relation}」。"
        ),
        "hexagram_theme": f"{base_theme['theme']}：{base_theme['guidance']}",
        "hexagram_knowledge": {
            "gist_summary": base_theme["gist_summary"],
            "risk_note": base_theme["risk_note"],
            "recommended_actions": base_theme["recommended_actions"],
            "tags": base_theme["tags"],
            "chapter_group": base_theme["chapter_group"],
        },
        "body_use_assessment": relation_note,
        "moving_line_focus": phase_for_moving_line(moving_line),
        "derived_hexagram_views": [
            f"變卦「{facts['changed_hexagram']}」提示後續趨勢：{changed_theme['theme']}。",
            f"互卦「{facts['mutual_hexagram']}」提示中段內情：{mutual_theme['theme']}。",
            f"錯卦「{facts['wrong_hexagram']}」可看反面風險與對立面。",
            f"綜卦「{facts['zong_hexagram']}」可看換位後的視角。",
        ],
        "practical_guidance": [
            "先把問題收斂成一個具體行動，不要同時問太多事。",
            f"本卦主旨：{base_theme['gist_summary']}",
            f"風險提醒：{base_theme['risk_note']}",
            *[f"建議：{item}" for item in base_theme["recommended_actions"]],
            "若要做決策，先做低成本驗證，再投入大資源。",
        ],
        "source_layer_weights": source_layer_summary(),
        "method_boundary": method_boundary,
        "reading_priority": reading_priority,
        "confidence": confidence,
        "classical_tags": classical_tags,
    }
    if classical_tags:
        interpretation["practical_guidance"].insert(
            1,
            f"關鍵標籤：{'、'.join(classical_tags['tags'])}。核心句：{classical_tags['quote']}",
        )

    uncertainties = [
        "此為傳統象意與規則引擎建議，不保證事件必然應驗。",
        "若曆法 policy、體用 policy 或流派不同，解讀可能有差異。",
        *method_boundary["limits"],
        *confidence["warnings"],
    ]
    return {
        "facts": facts,
        "rule_trace": result["rule_trace"],
        "scripture_evidence": evidence,
        "interpretation": interpretation,
        "alternatives": [
            "若採不同體用 policy，體用關係可能改變，宜在進階設定中版本化。",
            "若同題反覆請卦，建議回到第一次卦與後驗追蹤，而不是一直重算。",
        ],
        "uncertainties": uncertainties,
    }


__all__ = [
    "CORE_HEXAGRAM_TAGS",
    "ELEMENT_CONTROLS",
    "ELEMENT_GENERATES",
    "METHOD_BOUNDARIES",
    "SOURCE_LAYER_WEIGHTS",
    "TRIGRAM_ELEMENTS",
    "build_rule_interpretation_from_result",
    "confidence_profile",
    "core_hexagram_tags",
    "method_boundary_for",
    "phase_for_moving_line",
    "reading_priority_for_single_moving_line",
    "relation_between",
    "source_layer_summary",
]
