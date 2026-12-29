import pytest

from meihua_yishu.calendar import (
    CalendarPolicy,
    approximate_lichun_date,
    branch_for_hour,
    branch_for_lunar_year,
    normalize_civil_time,
)


def test_hour_branch_mapping():
    assert branch_for_hour(23) == ("子", 1)
    assert branch_for_hour(0) == ("子", 1)
    assert branch_for_hour(1) == ("丑", 2)
    assert branch_for_hour(5) == ("卯", 4)


def test_lunar_year_branch_mapping():
    assert branch_for_lunar_year(2020) == ("子", 1)
    assert branch_for_lunar_year(2024) == ("辰", 5)
    assert branch_for_lunar_year(2025) == ("巳", 6)
    assert branch_for_lunar_year(2026) == ("午", 7)


def test_day_boundary_policy_zi_hour_rollover_vs_civil_midnight():
    ts = "2026-05-11T23:30:00+08:00"
    civil = normalize_civil_time(
        ts,
        "Asia/Taipei",
        policy=CalendarPolicy(day_boundary_mode="civil_midnight"),
    )
    zi_roll = normalize_civil_time(
        ts,
        "Asia/Taipei",
        policy=CalendarPolicy(day_boundary_mode="zi_hour_rollover"),
    )
    assert civil["derived_chronology"]["hour_branch"] == "子"
    assert zi_roll["derived_chronology"]["hour_branch"] == "子"
    assert zi_roll["derived_chronology"]["lunar_day_num"] != civil["derived_chronology"]["lunar_day_num"]


def test_year_boundary_policy_lichun_vs_lunar_new_year():
    # In 2025, Lunar New Year fell on Jan 29 while Lichun fell on Feb 3.
    assert approximate_lichun_date(2025).isoformat() == "2025-02-03"
    ts = "2025-01-31T10:00:00+08:00"
    lunar_ny = normalize_civil_time(
        ts,
        "Asia/Taipei",
        policy=CalendarPolicy(year_boundary_mode="lunar_new_year"),
    )
    lichun = normalize_civil_time(
        ts,
        "Asia/Taipei",
        policy=CalendarPolicy(year_boundary_mode="lichun"),
    )
    assert lunar_ny["derived_chronology"]["lunar_year"] == 2025
    assert lunar_ny["derived_chronology"]["lunar_year_branch"] == "巳"
    assert lichun["derived_chronology"]["lunar_year"] == 2024
    assert lichun["derived_chronology"]["lunar_year_branch"] == "辰"


def test_calendar_rejections_and_tz_errors():
    with pytest.raises(ValueError, match="leap second"):
        normalize_civil_time("2026-05-11T23:59:60+08:00", "Asia/Taipei")
    with pytest.raises(ValueError, match="unknown tzid"):
        normalize_civil_time("2026-05-11T10:00:00+08:00", "Invalid/Zone")
    with pytest.raises(ValueError, match="1901-2100"):
        normalize_civil_time("1899-05-11T10:00:00+08:00", "Asia/Taipei")
    with pytest.raises(ValueError, match="unsupported year_boundary_mode"):
        normalize_civil_time(
            "2026-05-11T10:00:00+08:00",
            "Asia/Taipei",
            policy=CalendarPolicy(year_boundary_mode="unknown"),
        )
