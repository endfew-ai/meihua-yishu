"""Django calendar service delegating normalization to `meihua_yishu.calendar`."""

from __future__ import annotations

from django.conf import settings

from meihua_yishu.calendar import (
    BRANCH_NUMBERS,
    BRANCHES,
    CalendarPolicy,
    approximate_lichun_date,
    branch_for_hour,
    branch_for_lunar_year,
    parse_iso_timestamp,
)
from meihua_yishu.calendar import normalize_civil_time as _core_normalize_civil_time


def normalize_civil_time(
    timestamp: str,
    tzid: str,
    *,
    fold: int = 0,
    policy: CalendarPolicy | None = None,
) -> dict:
    """Normalize a timestamp using project-configured tzdb/algorithm versions."""
    return _core_normalize_civil_time(
        timestamp,
        tzid,
        fold=fold,
        policy=policy,
        tzdb_version=getattr(settings, "MEIHUA_TZDB_VERSION", "system"),
        algorithm_version=getattr(settings, "MEIHUA_ALGORITHM_VERSION", "mhys-time-v1"),
    )


__all__ = [
    "BRANCHES",
    "BRANCH_NUMBERS",
    "CalendarPolicy",
    "approximate_lichun_date",
    "branch_for_hour",
    "branch_for_lunar_year",
    "normalize_civil_time",
    "parse_iso_timestamp",
]
