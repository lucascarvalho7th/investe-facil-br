"""Stock exchange ETFs from B3's official historical quotes (COTAHIST files).

We only show index ETFs: they are the simplest way for a beginner to understand
"the stock market", and showing individual stocks could read as a recommendation.
"""

from __future__ import annotations

import logging
import zipfile
from datetime import date, datetime
from pathlib import Path

from . import http, metrics
from .output import Source

log = logging.getLogger(__name__)

COTAHIST_URL = "https://bvmf.bmfbovespa.com.br/InstDados/SerHist/COTAHIST_A{year}.ZIP"
INFO_URL = "https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/historico/mercado-a-vista/series-historicas/"

# ticker: (index it follows, plain description, group, pays income to holders?)
# Fixed-income ETFs (IMAB11, B5P211, LFTS11...) are not in the COTAHIST files, so they are not listed.
ETFS = {
    "BOVA11": ("Ibovespa", "As ~85 ações mais negociadas da bolsa brasileira", "Ações Brasil", False),
    "SMAL11": ("Small Caps (SMLL)", "Empresas brasileiras menores, mais arriscadas", "Ações Brasil", False),
    "DIVO11": ("Dividendos (IDIV)", "Empresas que costumam pagar bons dividendos", "Ações Brasil", False),
    "IVVB11": ("S&P 500 (em reais)", "As 500 maiores empresas dos EUA, com variação do dólar", "Internacional", False),
    "XFIX11": ("IFIX", "Fundos imobiliários (FIIs) negociados na bolsa", "Fundos imobiliários", True),
    "GOLD11": ("Ouro", "Acompanha o preço do ouro em reais", "Outros", False),
}


def parse_cotahist(path: Path, tickers: set[str]) -> dict[str, list[tuple[date, float]]]:
    """Read the fixed-width COTAHIST layout and keep cash-market closing prices for `tickers`."""
    out: dict[str, list[tuple[date, float]]] = {t: [] for t in tickers}
    with zipfile.ZipFile(path) as zf:
        name = zf.namelist()[0]
        with zf.open(name) as fh:
            for raw in fh:
                if raw[:2] != b"01" or raw[24:27] != b"010":
                    continue
                ticker = raw[12:24].decode("latin-1").strip()
                if ticker not in out:
                    continue
                day = datetime.strptime(raw[2:10].decode(), "%Y%m%d").date()
                close = int(raw[108:121]) / 100
                out[ticker].append((day, close))
    return out


def collect(cache_dir: Path, today: date, cdi_daily: dict[date, float], months: int = 36) -> dict:
    prices: dict[str, list[tuple[date, float]]] = {t: [] for t in ETFS}
    years = range(today.year - (months // 12), today.year + 1)
    for year in years:
        dest = cache_dir / "b3" / f"COTAHIST_A{year}.ZIP"
        current = year == today.year
        path = http.download_cached(COTAHIST_URL.format(year=year), dest, max_age_hours=20 if current else None, timeout=900)
        for t, rows in parse_cotahist(path, set(ETFS)).items():
            prices[t].extend(rows)

    # COTAHIST is not sorted by date: sort (and de-duplicate) before anything else.
    prices = {t: sorted(set(rows)) for t, rows in prices.items()}
    cdi_m = metrics.cdi_monthly(cdi_daily)
    end = max((s[-1][0] for s in prices.values() if s), default=today)
    start = {n: date(end.year - n // 12, end.month, min(end.day, 28)) for n in (12, 36)}
    end_month = f"{end.year:04d}-{end.month:02d}"
    etfs = []
    for ticker, (index, desc, group, pays_income) in ETFS.items():
        s = metrics.adjust_splits(prices[ticker])
        if len(s) < 30:
            log.warning("ETF %s: not enough data, skipped", ticker)
            continue
        window = [(d, v) for d, v in s if d >= start[36]]
        monthly = [(m, v) for m, v in metrics.monthly_returns(s) if m != end_month and m > f"{start[36]:%Y-%m}"]
        beat, compared = metrics.months_beating(monthly, cdi_m)
        r12 = metrics.period_return(s, start[12], end)
        r36 = metrics.period_return(s, start[36], end) if s[0][0] <= start[36] else None
        etfs.append(
            {
                "ticker": ticker,
                "index": index,
                "description": desc,
                "group": group,
                "pays_income": pays_income,
                "last_price": s[-1][1],
                "last_date": s[-1][0],
                "first_date": s[0][0],
                "return_12m": r12,
                "return_36m": r36,
                "return_36m_annual": metrics.annualize(r36, 3) if r36 is not None else None,
                "volatility": metrics.volatility(window),
                "max_drawdown": metrics.max_drawdown(window),
                "months_beat_cdi": beat,
                "months_compared": compared,
                "month_end": [[m, round(v, 4)] for m, v in metrics.month_end_values(window)],
            }
        )
    return {
        "end_date": end,
        "cdi": {
            "return_12m": metrics.cdi_accumulated(cdi_daily, start[12], end),
            "return_36m": metrics.cdi_accumulated(cdi_daily, start[36], end),
        },
        "etfs": etfs,
        "source": Source(
            id="b3-cotahist",
            name="B3 — Séries históricas de cotações (COTAHIST), preço de fechamento",
            url=INFO_URL,
            note="Variação do preço da cota; não inclui proventos distribuídos (ex.: rendimentos de FIIs).",
        ).stamp(end),
    }
