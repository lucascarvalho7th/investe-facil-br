"""Pure performance calculations (no I/O), shared by funds and ETFs.

Conventions: returns are fractions (0.12 = 12%); a "series" is a list of (date, value)
pairs sorted by date; daily CDI is a mapping date -> daily rate as a fraction.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import date

TRADING_DAYS = 252
Series = Sequence[tuple[date, float]]


def value_at_or_before(series: Series, day: date) -> float | None:
    """Last value on or before `day` (series sorted ascending)."""
    found = None
    for d, v in series:
        if d > day:
            break
        found = v
    return found


def period_return(series: Series, start: date, end: date) -> float | None:
    """Total return between the last values on/before `start` and `end`."""
    first = value_at_or_before(series, start)
    last = value_at_or_before(series, end)
    if first is None or last is None or first <= 0:
        return None
    return last / first - 1


def annualize(total: float, years: float) -> float:
    return (1 + total) ** (1 / years) - 1


def daily_returns(series: Series) -> list[float]:
    out = []
    for (_, a), (_, b) in zip(series, series[1:]):
        if a > 0:
            out.append(b / a - 1)
    return out


def volatility(series: Series) -> float | None:
    """Annualized standard deviation of daily log returns (the usual "risco" number)."""
    logs = [math.log(1 + r) for r in daily_returns(series) if r > -1]
    if len(logs) < 20:
        return None
    mean = sum(logs) / len(logs)
    var = sum((x - mean) ** 2 for x in logs) / (len(logs) - 1)
    return math.sqrt(var) * math.sqrt(TRADING_DAYS)


def max_drawdown(series: Series) -> float | None:
    """Largest peak-to-trough fall, as a negative fraction (-0.2 = caiu 20% do pico)."""
    peak = None
    worst = 0.0
    for _, v in series:
        if peak is None or v > peak:
            peak = v
        if peak and peak > 0:
            worst = min(worst, v / peak - 1)
    return worst if peak is not None else None


def month_end_values(series: Series) -> list[tuple[str, float]]:
    """Last value of each calendar month -> [("2026-11", v), ...]."""
    out: dict[str, float] = {}
    for d, v in series:
        out[f"{d.year:04d}-{d.month:02d}"] = v
    return list(out.items())


def monthly_returns(series: Series) -> list[tuple[str, float]]:
    """Return of each complete month, from consecutive month-end values."""
    ends = month_end_values(series)
    return [(m2, v2 / v1 - 1) for (_, v1), (m2, v2) in zip(ends, ends[1:]) if v1 > 0]


def cdi_accumulated(cdi_daily: Mapping[date, float], start: date, end: date) -> float:
    """CDI accumulated over business days strictly after `start` up to and including `end`."""
    acc = 1.0
    for d, rate in cdi_daily.items():
        if start < d <= end:
            acc *= 1 + rate
    return acc - 1


def cdi_monthly(cdi_daily: Mapping[date, float]) -> dict[str, float]:
    """Compound the daily CDI into calendar-month returns -> {"2026-11": 0.0105, ...}."""
    acc: dict[str, float] = {}
    for d, rate in sorted(cdi_daily.items()):
        key = f"{d.year:04d}-{d.month:02d}"
        acc[key] = (1 + acc.get(key, 0.0)) * (1 + rate) - 1
    return acc


def months_beating(monthly: Sequence[tuple[str, float]], benchmark: Mapping[str, float]) -> tuple[int, int]:
    """(months the asset beat the benchmark, months compared)."""
    beat = total = 0
    for month, r in monthly:
        if month in benchmark:
            total += 1
            beat += r > benchmark[month]
    return beat, total


def pct_of_cdi(total_return: float | None, cdi_total: float) -> float | None:
    """Return expressed as % of the CDI in the same period (1.05 = 105% do CDI).

    Only meaningful when both are positive; otherwise returns None to avoid misleading numbers.
    """
    if total_return is None or cdi_total <= 0 or total_return <= -1:
        return None
    return total_return / cdi_total


def adjust_splits(series: Series, threshold: float = 0.4) -> list[tuple[date, float]]:
    """Undo share splits/reverse splits in a price series.

    A one-day move bigger than `threshold` whose ratio is close to an integer (2..20)
    or its inverse is treated as a split, and earlier prices are rescaled.
    """
    adjusted = [(d, v) for d, v in series]
    for i in range(len(adjusted) - 1, 0, -1):
        prev, cur = adjusted[i - 1][1], adjusted[i][1]
        if prev <= 0 or cur <= 0:
            continue
        ratio = prev / cur
        if abs(cur / prev - 1) <= threshold:
            continue
        for k in range(2, 21):
            for factor in (k, 1 / k):
                if abs(ratio / factor - 1) < 0.08:
                    adjusted[:i] = [(d, v / factor) for d, v in adjusted[:i]]
                    break
            else:
                continue
            break
    return adjusted
