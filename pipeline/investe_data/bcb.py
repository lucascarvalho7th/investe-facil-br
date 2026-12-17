"""Banco Central do Brasil: SGS time series (Selic, CDI, IPCA, poupança) and the Focus survey."""

from __future__ import annotations

import logging
import urllib.parse
from datetime import date, datetime, timedelta

from . import http
from .output import Source

log = logging.getLogger(__name__)

SGS_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados"
FOCUS_URL = "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais"

# code: (short name, description shown on the site, unit)
SERIES = {
    432: ("selic", "Meta Selic definida pelo Copom", "% ao ano"),
    4389: ("cdi", "CDI anualizado (base 252 dias úteis)", "% ao ano"),
    12: ("cdi_daily", "CDI diário", "% ao dia"),
    13522: ("ipca_12m", "IPCA acumulado em 12 meses", "%"),
    433: ("ipca_month", "IPCA mensal", "% no mês"),
    195: ("poupanca", "Rendimento da poupança (depósitos a partir de 04/05/2012)", "% no mês"),
}


def sgs_source(code: int) -> Source:
    name, desc, _ = SERIES[code][0], SERIES[code][1], SERIES[code][2]
    return Source(
        id=f"bcb-sgs-{code}",
        name=f"Banco Central do Brasil — SGS {code} ({desc})",
        url=f"{SGS_URL.format(code=code)}/ultimos/10?formato=json",
    )


def _parse_date(s: str) -> date:
    return datetime.strptime(s, "%d/%m/%Y").date()


def fetch_sgs(code: int, start: date, end: date) -> list[tuple[date, float]]:
    """Download an SGS series between two dates (the API limits daily series to 10 years per call)."""
    out: list[tuple[date, float]] = []
    chunk_start = start
    while chunk_start <= end:
        chunk_end = min(end, chunk_start.replace(year=chunk_start.year + 9))
        params = {
            "formato": "json",
            "dataInicial": chunk_start.strftime("%d/%m/%Y"),
            "dataFinal": chunk_end.strftime("%d/%m/%Y"),
        }
        for row in http.get(SGS_URL.format(code=code), params=params).json():
            out.append((_parse_date(row["data"]), float(row["valor"])))
        chunk_start = chunk_end + timedelta(days=1)
    out.sort()
    return out


def latest(code: int, today: date, lookback_days: int = 120) -> tuple[date, float]:
    """Most recent value dated on or before today."""
    rows = [r for r in fetch_sgs(code, today - timedelta(days=lookback_days), today) if r[0] <= today]
    if not rows:
        raise http.FetchError(f"SGS {code}: no data in the last {lookback_days} days")
    return rows[-1]


def fetch_focus(today: date) -> dict:
    """Median market expectations (Boletim Focus) for IPCA and Selic, current year + 3."""
    years = [str(today.year + i) for i in range(4)]
    params = {
        "$filter": "(Indicador eq 'IPCA' or Indicador eq 'Selic') and baseCalculo eq 0",
        "$orderby": "Data desc",
        "$top": "200",
        "$format": "json",
        "$select": "Indicador,Data,DataReferencia,Mediana",
    }
    # OData rejects '+' for spaces, so encode with %20 ourselves.
    query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    rows = http.get(f"{FOCUS_URL}?{query}").json()["value"]
    if not rows:
        raise http.FetchError("Focus: empty response")
    survey_date = max(r["Data"] for r in rows)
    result: dict[str, list[dict]] = {"ipca": [], "selic": []}
    for r in rows:
        if r["Data"] == survey_date and r["DataReferencia"] in years:
            result[r["Indicador"].lower()].append({"year": int(r["DataReferencia"]), "median": r["Mediana"]})
    for v in result.values():
        v.sort(key=lambda x: x["year"])
    source = Source(
        id="bcb-focus",
        name="Banco Central do Brasil — Boletim Focus (mediana das expectativas de mercado)",
        url="https://www.bcb.gov.br/publicacoes/focus",
    ).stamp(survey_date)
    return {**result, "survey_date": survey_date, "source": source}


def collect(today: date, history_months: int = 60) -> tuple[dict, dict[date, float]]:
    """Return (indicators payload, daily CDI as fractions for the funds/ETF calculations)."""
    indicators: dict = {}
    for code in (432, 4389, 13522, 195):
        key, desc, unit = SERIES[code]
        d, v = latest(code, today)
        indicators[key] = {"value": v, "unit": unit, "label": desc, "date": d, "source": sgs_source(code).stamp(d)}

    hist_start = date(today.year - history_months // 12 - 1, 1, 1)
    cdi_daily_raw = fetch_sgs(12, hist_start, today)
    cdi_daily = {d: v / 100 for d, v in cdi_daily_raw}
    ipca_month = fetch_sgs(433, hist_start, today)

    from .metrics import cdi_monthly

    cdi_m = cdi_monthly(cdi_daily)
    months = sorted(cdi_m)[-history_months:]
    ipca_by_month = {f"{d.year:04d}-{d.month:02d}": v / 100 for d, v in ipca_month}
    indicators["history"] = {
        "months": months,
        "cdi": [cdi_m[m] for m in months],
        "ipca": [ipca_by_month.get(m) for m in months],
        "sources": [sgs_source(12).stamp(cdi_daily_raw[-1][0]), sgs_source(433).stamp(ipca_month[-1][0])],
    }
    try:
        indicators["focus"] = fetch_focus(today)
    except Exception as exc:  # Focus is a nice-to-have
        log.warning("Focus survey unavailable: %s", exc)
    return indicators, cdi_daily
