import zipfile
from datetime import date

import polars as pl

from investe_data import b3, cvm


def cotahist_line(day: str, ticker: str, close_cents: int, market: str = "010") -> bytes:
    line = bytearray(b" " * 245)
    line[0:2] = b"01"
    line[2:10] = day.encode()
    line[10:12] = b"14"
    line[12:24] = ticker.ljust(12).encode()
    line[24:27] = market.encode()
    line[108:121] = str(close_cents).zfill(13).encode()
    return bytes(line) + b"\n"


def test_parse_cotahist_filters_market_and_ticker(tmp_path):
    path = tmp_path / "COTAHIST_A2026.ZIP"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(
            "COTAHIST_A2026.TXT",
            b"00COTAHIST.2026\n"
            + cotahist_line("20261216", "BOVA11", 16105)
            + cotahist_line("20261215", "BOVA11", 16200)
            + cotahist_line("20261216", "BOVA11F", 99999, market="020")  # fractional market: ignored
            + cotahist_line("20261216", "PETR4", 3000),  # not tracked
        )
    out = b3.parse_cotahist(path, {"BOVA11"})
    assert sorted(out["BOVA11"]) == [(date(2026, 12, 15), 162.0), (date(2026, 12, 16), 161.05)]


def test_cnpj_helpers():
    assert cvm.digits("00.017.024/0001-53") == "00017024000153"
    assert cvm.format_cnpj("00017024000153") == "00.017.024/0001-53"


def test_compute_filters_and_metrics():
    days = [date(2023, 12, 1)]
    from datetime import timedelta

    while days[-1] < date(2026, 12, 16):
        nxt = days[-1] + timedelta(days=1)
        if nxt.weekday() < 5:
            days.append(nxt)
        else:
            days.append(nxt + timedelta(days=7 - nxt.weekday()))
    cdi = {d: 0.0005 for d in days}
    rows = []
    for i, d in enumerate(days):
        rows.append(("11111111000111", d, 1.0006**i, 1e8, 1000))  # beats CDI every day
        rows.append(("22222222000122", d, 1.0004**i, 1e8, 1000))  # loses to CDI
        rows.append(("33333333000133", d, 1.0006**i, 1e6, 1000))  # too small
    daily = pl.DataFrame(rows, schema=["cnpj", "date", "quota", "net_assets", "shareholders"], orient="row")
    universe = pl.DataFrame(
        {
            "cnpj": ["11111111000111", "22222222000122", "33333333000133"],
            "legal_name": ["FUNDO A", "FUNDO B", "FUNDO C"],
            "category": ["Renda Fixa"] * 3,
            "anbima_class": [None] * 3,
            "benchmark": ["DI de um dia"] * 3,
            "long_term_tax": [True] * 3,
            "gestor": ["G"] * 3,
        }
    )
    empty = pl.DataFrame(schema={"cnpj": pl.String})
    end, funds = cvm.compute(universe, daily, empty, empty, cdi, cvm.Filters())
    assert end == date(2026, 12, 16)
    names = {f["name"]: f for f in funds}
    assert set(names) == {"FUNDO A", "FUNDO B"}
    assert names["FUNDO A"]["months_beat_cdi"] == names["FUNDO A"]["months_compared"] > 30
    assert names["FUNDO B"]["months_beat_cdi"] == 0
    assert names["FUNDO A"]["pct_cdi_36m"] > 1 > names["FUNDO B"]["pct_cdi_36m"]
