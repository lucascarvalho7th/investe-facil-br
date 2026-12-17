from datetime import date

import pytest

from investe_data import metrics as m


def series(*values, start=date(2026, 1, 1)):
    from datetime import timedelta

    return [(start + timedelta(days=i), v) for i, v in enumerate(values)]


def test_period_return_uses_last_value_on_or_before():
    s = [(date(2026, 1, 2), 100.0), (date(2026, 1, 5), 110.0), (date(2026, 2, 2), 121.0)]
    assert m.period_return(s, date(2026, 1, 3), date(2026, 2, 10)) == pytest.approx(0.21)
    assert m.period_return(s, date(2025, 12, 1), date(2026, 2, 10)) is None


def test_annualize():
    assert m.annualize(0.21, 2) == pytest.approx(0.10)


def test_max_drawdown():
    s = series(100, 120, 90, 130, 117)
    assert m.max_drawdown(s) == pytest.approx(-0.25)


def test_volatility_constant_growth_is_zero():
    s = series(*[100 * 1.001**i for i in range(60)])
    assert m.volatility(s) == pytest.approx(0, abs=1e-9)


def test_volatility_needs_enough_points():
    assert m.volatility(series(1, 2, 3)) is None


def test_monthly_returns_and_cdi_comparison():
    s = [(date(2026, 1, 30), 100.0), (date(2026, 2, 27), 101.0), (date(2026, 3, 31), 101.5)]
    monthly = m.monthly_returns(s)
    assert [k for k, _ in monthly] == ["2026-02", "2026-03"]
    assert monthly[0][1] == pytest.approx(0.01)
    beat, total = m.months_beating(monthly, {"2026-02": 0.009, "2026-03": 0.01})
    assert (beat, total) == (1, 2)


def test_cdi_accumulated_and_monthly():
    cdi = {date(2026, 1, 2): 0.0005, date(2026, 1, 5): 0.0005, date(2026, 2, 2): 0.0005}
    assert m.cdi_accumulated(cdi, date(2026, 1, 2), date(2026, 2, 2)) == pytest.approx(1.0005**2 - 1)
    monthly = m.cdi_monthly(cdi)
    assert monthly["2026-01"] == pytest.approx(1.0005**2 - 1)
    assert monthly["2026-02"] == pytest.approx(0.0005)


def test_pct_of_cdi():
    assert m.pct_of_cdi(0.11, 0.10) == pytest.approx(1.1)
    assert m.pct_of_cdi(0.05, 0.0) is None
    assert m.pct_of_cdi(None, 0.1) is None


def test_adjust_splits_removes_fake_crash():
    s = series(100, 102, 10.3, 10.4)  # 1:10 split on day 3
    adj = m.adjust_splits(s)
    assert [round(v, 2) for _, v in adj] == [10.0, 10.2, 10.3, 10.4]


def test_adjust_splits_keeps_real_moves():
    s = series(100, 70, 72)  # -30%: below threshold, not a split
    assert m.adjust_splits(s) == s
