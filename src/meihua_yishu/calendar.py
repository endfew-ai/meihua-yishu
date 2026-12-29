"""Civil-to-lunar and sexagenary chronology normalization with explicit policies."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from meihua_yishu.engine import ALGORITHM_VERSION

BRANCHES = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
BRANCH_NUMBERS = {branch: index + 1 for index, branch in enumerate(BRANCHES)}

VALID_YEAR_BOUNDARY_MODES = {"lunar_new_year", "lichun"}
VALID_MONTH_MODES = {"lunar_month_number"}
VALID_HOUR_MODES = {"branch_23_to_01"}
VALID_DAY_BOUNDARY_MODES = {"civil_midnight", "zi_hour_rollover"}
VALID_LEAP_SECOND_POLICIES = {"reject"}


@dataclass(frozen=True)
class CalendarPolicy:
    """Explicit chronology conversion rules for reproducible Mei Hua casting."""

    calendar_mode: str = "lunar"
    year_boundary_mode: str = "lunar_new_year"
    month_mode: str = "lunar_month_number"
    hour_mode: str = "branch_23_to_01"
    day_boundary_mode: str = "civil_midnight"
    leap_second_policy: str = "reject"

    def validate(self) -> None:
        if self.calendar_mode != "lunar":
            raise ValueError("calendar_mode currently supports 'lunar' for timestamp normalization")
        if self.year_boundary_mode not in VALID_YEAR_BOUNDARY_MODES:
            raise ValueError(
                f"unsupported year_boundary_mode '{self.year_boundary_mode}'; "
                f"expected one of {sorted(VALID_YEAR_BOUNDARY_MODES)}"
            )
        if self.month_mode not in VALID_MONTH_MODES:
            raise ValueError(f"unsupported month_mode '{self.month_mode}'")
        if self.hour_mode not in VALID_HOUR_MODES:
            raise ValueError(f"unsupported hour_mode '{self.hour_mode}'")
        if self.day_boundary_mode not in VALID_DAY_BOUNDARY_MODES:
            raise ValueError(
                f"unsupported day_boundary_mode '{self.day_boundary_mode}'; "
                f"expected one of {sorted(VALID_DAY_BOUNDARY_MODES)}"
            )
        if self.leap_second_policy not in VALID_LEAP_SECOND_POLICIES:
            raise ValueError(f"unsupported leap_second_policy '{self.leap_second_policy}'")


def branch_for_hour(hour: int) -> tuple[str, int]:
    """Map civil hour 0..23 to traditional Earthly Branch and 1..12 index (23:00-00:59 = 子/1)."""
    if hour < 0 or hour > 23:
        raise ValueError(f"hour must be 0..23, got {hour}")
    index = 0 if hour == 23 else ((hour + 1) // 2) % 12
    return BRANCHES[index], index + 1


def branch_for_lunar_year(lunar_year: int) -> tuple[str, int]:
    """Map year integer to Earthly Branch and 1..12 index (2020 = 庚子)."""
    index = (lunar_year - 2020) % 12
    return BRANCHES[index], index + 1


def approximate_lichun_date(year: int) -> date:
    """Compute the February Start of Spring (立春) date in 1901-2100."""
    if year < 1901 or year > 2100:
        raise ValueError("lichun boundary calculation supports years 1901-2100")
    if year <= 2000:
        y = 100 if year == 2000 else year % 100
        day = int(y * 0.2422 + 4.6295) - int((y - 1) / 4)
    else:
        y = year - 2000
        day = int(y * 0.2422 + 3.87) - int((y - 1) / 4)
    return date(year, 2, day)


def parse_iso_timestamp(value: str, tzid: str, fold: int = 0) -> datetime:
    """Parse an ISO-8601 timestamp into an IANA timezone-aware datetime."""
    if fold not in {0, 1}:
        raise ValueError("fold must be 0 or 1")
    if ":60" in value:
        raise ValueError("leap second timestamps are rejected by policy")
    try:
        zone = ZoneInfo(tzid)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"unknown tzid: {tzid}") from exc

    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=zone, fold=fold)
    return parsed.astimezone(zone).replace(fold=fold)


def normalize_civil_time(
    timestamp: str,
    tzid: str = "Asia/Taipei",
    *,
    fold: int = 0,
    policy: CalendarPolicy | None = None,
    tzdb_version: str = "system",
    algorithm_version: str = ALGORITHM_VERSION,
) -> dict[str, Any]:
    """Normalize a civil ISO timestamp into explicit lunar/branch chronology."""
    active_policy = policy or CalendarPolicy()
    active_policy.validate()

    local_dt = parse_iso_timestamp(timestamp, tzid, fold)
    if local_dt.year < 1901 or local_dt.year > 2100:
        raise ValueError(
            "civil-to-lunar conversion supports 1901-2100; use normalized input outside it"
        )

    try:
        from lunardate import LunarDate
    except ImportError as exc:
        raise RuntimeError("lunardate package is required for timestamp normalization") from exc

    effective_date = local_dt.date()
    rule_trace = ["timestamp parsed with IANA tzid"]

    if active_policy.day_boundary_mode == "zi_hour_rollover" and local_dt.hour == 23:
        effective_date = effective_date + timedelta(days=1)
        rule_trace.append("day rolled forward +1 day at 23:00 under zi_hour_rollover policy")
    else:
        rule_trace.append("civil_midnight day boundary applied")

    lunar = LunarDate.fromSolarDate(effective_date.year, effective_date.month, effective_date.day)
    rule_trace.append("civil date converted to lunar date in 1901-2100 supported range")

    if active_policy.year_boundary_mode == "lichun":
        lichun_day = approximate_lichun_date(effective_date.year)
        branch_year = effective_date.year - 1 if effective_date < lichun_day else effective_date.year
        rule_trace.append(f"year branch anchored at Start of Spring (立春 {lichun_day.isoformat()})")
    else:
        branch_year = lunar.year
        rule_trace.append("year branch anchored at lunar_new_year")

    year_branch, year_num = branch_for_lunar_year(branch_year)
    hour_branch, hour_num = branch_for_hour(local_dt.hour)
    rule_trace.append("hour branch mapped with 子 hour at 23:00-00:59")

    return {
        "ts_local": local_dt.isoformat(),
        "ts_utc": local_dt.astimezone(ZoneInfo("UTC")).isoformat(),
        "tzid": tzid,
        "fold": fold,
        "calendar_mode": active_policy.calendar_mode,
        "year_boundary_mode": active_policy.year_boundary_mode,
        "month_mode": active_policy.month_mode,
        "hour_mode": active_policy.hour_mode,
        "day_boundary_mode": active_policy.day_boundary_mode,
        "leap_second_policy": active_policy.leap_second_policy,
        "tzdb_version": tzdb_version,
        "algorithm_version": algorithm_version,
        "derived_chronology": {
            "lunar_year": branch_year,
            "lunar_year_branch": year_branch,
            "lunar_year_num": year_num,
            "lunar_month_num": lunar.month,
            "lunar_day_num": lunar.day,
            "is_leap_month": bool(lunar.isLeapMonth),
            "hour_branch": hour_branch,
            "hour_num": hour_num,
        },
        "rule_trace": rule_trace,
    }
