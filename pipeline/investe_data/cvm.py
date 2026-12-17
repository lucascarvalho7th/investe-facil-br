"""Investment funds from CVM open data (dados.cvm.gov.br): registry, daily quotas, lâmina and extrato.

The ranking only keeps funds a beginner can actually buy and that have enough history:
open-ended FIF classes for the general public (not exclusive, not for qualified/professional
investors, not pension-only), in normal operation, with at least R$ 50 million of net assets,
500 shareholders and 36 months of quotas.
"""

from __future__ import annotations

import io
import logging
import re
import zipfile
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import polars as pl

from . import http, metrics
from .output import Source

log = logging.getLogger(__name__)

BASE = "https://dados.cvm.gov.br/dados/FI"
REGISTRY_URL = f"{BASE}/CAD/DADOS/registro_fundo_classe.zip"
DAILY_URL = f"{BASE}/DOC/INF_DIARIO/DADOS/inf_diario_fi_{{ym}}.zip"
LAMINA_URL = f"{BASE}/DOC/LAMINA/DADOS/lamina_fi_{{ym}}.zip"
EXTRATO_URL = f"{BASE}/DOC/EXTRATO/DADOS/extrato_fi_{{year}}.csv"

CATEGORIES = {"Renda Fixa", "Multimercado", "Ações", "Cambial"}


@dataclass
class Filters:
    min_net_assets: float = 50_000_000
    min_shareholders: int = 500
    months: int = 36
    max_daily_move: float = 0.30  # bigger one-day moves are treated as data errors


def digits(cnpj: str | None) -> str:
    return re.sub(r"\D", "", cnpj or "").zfill(14)


def format_cnpj(d: str) -> str:
    return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"


def _read_csv(data: bytes) -> pl.DataFrame:
    return pl.read_csv(
        io.BytesIO(data),
        separator=";",
        encoding="latin1",
        infer_schema_length=0,  # everything as text; we cast what we use
        quote_char=None,
        truncate_ragged_lines=True,
    )


def _zip_member(path: Path, name: str) -> bytes:
    with zipfile.ZipFile(path) as zf:
        return zf.read(name)


def _months_back(end: date, n: int) -> list[str]:
    y, m = end.year, end.month
    out = []
    for _ in range(n):
        out.append(f"{y:04d}{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out[::-1]


def _num(col: str) -> pl.Expr:
    return pl.col(col).str.replace(",", ".").cast(pl.Float64, strict=False)


# ---------------------------------------------------------------- registry
def load_universe(cache_dir: Path) -> pl.DataFrame:
    """Fund classes a regular person can invest in, with name, category and manager."""
    path = http.download_cached(REGISTRY_URL, cache_dir / "cvm" / "registro_fundo_classe.zip", max_age_hours=24)
    classes = _read_csv(_zip_member(path, "registro_classe.csv"))
    funds = _read_csv(_zip_member(path, "registro_fundo.csv")).select(
        "ID_Registro_Fundo", pl.col("Gestor").alias("gestor")
    )
    uni = (
        classes.filter(
            (pl.col("Tipo_Classe") == "Classes de Cotas de Fundos FIF")
            & (pl.col("Situacao") == "Em Funcionamento Normal")
            & (pl.col("Forma_Condominio") == "Aberto")
            & (pl.col("Exclusivo") == "N")
            & (pl.col("Publico_Alvo") == "Público Geral")
            & pl.col("Classificacao").is_in(list(CATEGORIES))
            & ~pl.col("Classificacao_Anbima").fill_null("").str.starts_with("Previdência")
        )
        .join(funds, on="ID_Registro_Fundo", how="left")
        .select(
            pl.col("CNPJ_Classe").map_elements(digits, return_dtype=pl.String).alias("cnpj"),
            pl.col("Denominacao_Social").alias("legal_name"),
            pl.col("Classificacao").alias("category"),
            pl.col("Classificacao_Anbima").alias("anbima_class"),
            pl.col("Indicador_Desempenho").alias("benchmark"),
            (pl.col("Tributacao_Longo_Prazo") == "S").alias("long_term_tax"),
            pl.col("gestor"),
        )
        .unique(subset="cnpj", keep="first")
    )
    log.info("CVM universe: %d open public fund classes", uni.height)
    return uni


# ---------------------------------------------------------------- daily quotas
def load_daily(cache_dir: Path, today: date, cnpjs: set[str], months: int) -> pl.DataFrame:
    frames = []
    yms = _months_back(today, months + 2)
    recent = set(yms[-2:])  # CVM keeps revising the last two months
    for ym in yms:
        dest = cache_dir / "cvm" / "inf_diario" / f"inf_diario_fi_{ym}.zip"
        try:
            path = http.download_cached(DAILY_URL.format(ym=ym), dest, max_age_hours=20 if ym in recent else None)
        except http.FetchError as exc:
            if ym == yms[-1]:
                log.info("current month not published yet (%s)", exc)
                continue
            raise
        df = _read_csv(_zip_member(path, f"inf_diario_fi_{ym}.csv"))
        cnpj_col = "CNPJ_FUNDO_CLASSE" if "CNPJ_FUNDO_CLASSE" in df.columns else "CNPJ_FUNDO"
        if "ID_SUBCLASSE" in df.columns:
            df = df.filter(pl.col("ID_SUBCLASSE").is_null() | (pl.col("ID_SUBCLASSE") == ""))
        df = df.select(
            pl.col(cnpj_col).str.replace_all(r"\D", "").alias("cnpj"),
            pl.col("DT_COMPTC").str.to_date("%Y-%m-%d").alias("date"),
            _num("VL_QUOTA").alias("quota"),
            _num("VL_PATRIM_LIQ").alias("net_assets"),
            _num("NR_COTST").cast(pl.Int64, strict=False).alias("shareholders"),
        ).filter(pl.col("cnpj").is_in(list(cnpjs)) & (pl.col("quota") > 0))
        frames.append(df)
    daily = pl.concat(frames).unique(subset=["cnpj", "date"], keep="last").sort(["cnpj", "date"])
    log.info("CVM daily quotas: %d rows", daily.height)
    return daily


# ---------------------------------------------------------------- lâmina / extrato
def load_lamina(cache_dir: Path, today: date, months: int = 13) -> pl.DataFrame:
    """Latest lâmina per fund (fees, risk 1-5, minimum investment, redemption days)."""
    frames = []
    for ym in _months_back(today, months):
        dest = cache_dir / "cvm" / "lamina" / f"lamina_fi_{ym}.zip"
        try:
            path = http.download_cached(LAMINA_URL.format(ym=ym), dest, max_age_hours=None if ym < _months_back(today, 2)[0] else 24)
        except http.FetchError:
            continue
        df = _read_csv(_zip_member(path, f"lamina_fi_{ym}.csv"))
        if "ID_SUBCLASSE" in df.columns:
            df = df.filter(pl.col("ID_SUBCLASSE").is_null() | (pl.col("ID_SUBCLASSE") == ""))
        frames.append(
            df.select(
                pl.col("CNPJ_FUNDO_CLASSE").str.replace_all(r"\D", "").alias("cnpj"),
                pl.col("DT_COMPTC").alias("lamina_date"),
                pl.col("NM_FANTASIA").alias("trade_name"),
                pl.col("CLASSE_RISCO_ADMIN").cast(pl.Int64, strict=False).alias("risk_class"),
                pl.coalesce(_num("TAXA_ADM"), _num("TAXA_ADM_MAX")).alias("admin_fee"),
                pl.col("TAXA_PERFM").alias("perf_fee_text"),
                _num("INVEST_INICIAL_MIN").alias("min_investment"),
                pl.col("QT_DIA_CONVERSAO_COTA_RESGATE").cast(pl.Int64, strict=False).alias("conv_days"),
                pl.col("QT_DIA_PAGTO_RESGATE").cast(pl.Int64, strict=False).alias("pay_days"),
                pl.col("QT_DIA_CAREN").cast(pl.Int64, strict=False).alias("grace_days"),
                pl.col("ENDER_ELETRONICO").alias("website"),
            )
        )
    if not frames:
        return pl.DataFrame(schema={"cnpj": pl.String})
    return pl.concat(frames).sort("lamina_date").unique(subset="cnpj", keep="last")


def load_extrato(cache_dir: Path, today: date) -> pl.DataFrame:
    """Fallback fee / liquidity data for funds without a recent lâmina."""
    frames = []
    for year in (today.year - 1, today.year):
        dest = cache_dir / "cvm" / "extrato" / f"extrato_fi_{year}.csv"
        try:
            path = http.download_cached(EXTRATO_URL.format(year=year), dest, max_age_hours=None if year < today.year else 24)
        except http.FetchError:
            continue
        df = _read_csv(path.read_bytes())
        frames.append(
            df.select(
                pl.col("CNPJ_FUNDO_CLASSE").str.replace_all(r"\D", "").alias("cnpj"),
                pl.col("DT_COMPTC").alias("extrato_date"),
                _num("TAXA_ADM").alias("x_admin_fee"),
                (pl.col("EXISTE_TAXA_PERFM") == "S").alias("x_perf_fee"),
                _num("APLIC_MIN").alias("x_min_investment"),
                pl.col("QT_DIA_RESGATE_COTAS").cast(pl.Int64, strict=False).alias("x_conv_days"),
                pl.col("QT_DIA_PAGTO_RESGATE").cast(pl.Int64, strict=False).alias("x_pay_days"),
            )
        )
    if not frames:
        return pl.DataFrame(schema={"cnpj": pl.String})
    return pl.concat(frames).sort("extrato_date").unique(subset="cnpj", keep="last")


# ---------------------------------------------------------------- metrics
def _months_ago(d: date, n: int) -> date:
    y, m = d.year, d.month - n
    while m <= 0:
        y, m = y - 1, m + 12
    day = min(d.day, 28)
    return date(y, m, day)


def _has_perf_fee(text: str | None) -> bool:
    if not text:
        return False
    t = text.strip().lower()
    return t not in {"", "0", "0.00", "0,00", "não há", "nao ha", "não se aplica", "n/a"} and not t.startswith("não")


def _sane_fee(v: float | None) -> float | None:
    return v if v is not None and 0 <= v <= 10 else None


def compute(
    universe: pl.DataFrame,
    daily: pl.DataFrame,
    lamina: pl.DataFrame,
    extrato: pl.DataFrame,
    cdi_daily: dict[date, float],
    f: Filters,
) -> tuple[date, list[dict]]:
    end = daily["date"].max()
    start = {n: _months_ago(end, n) for n in (12, 24, 36)}
    cdi_total = {n: metrics.cdi_accumulated(cdi_daily, start[n], end) for n in start}
    cdi_m = metrics.cdi_monthly(cdi_daily)
    window_start = start[f.months]
    end_month = f"{end.year:04d}-{end.month:02d}"

    last = daily.group_by("cnpj").agg(
        pl.col("date").min().alias("first"),
        pl.col("date").max().alias("last"),
        pl.col("net_assets").last().alias("net_assets"),
        pl.col("shareholders").last().alias("shareholders"),
    )
    eligible = last.filter(
        (pl.col("first") <= window_start + timedelta(days=7))
        & (pl.col("last") >= end - timedelta(days=10))
        & (pl.col("net_assets") >= f.min_net_assets)
        & (pl.col("shareholders") >= f.min_shareholders)
    )
    info = (
        eligible.join(universe, on="cnpj", how="inner")
        .join(lamina, on="cnpj", how="left")
        .join(extrato, on="cnpj", how="left")
    )
    quotas = (
        daily.filter(pl.col("cnpj").is_in(info["cnpj"].to_list()) & (pl.col("date") >= window_start - timedelta(days=7)))
        .group_by("cnpj")
        .agg(pl.col("date"), pl.col("quota"))
    )
    q_by = {r["cnpj"]: list(zip(r["date"], r["quota"])) for r in quotas.iter_rows(named=True)}

    funds, dropped = [], 0
    for r in info.iter_rows(named=True):
        s = q_by.get(r["cnpj"], [])
        if len(s) < 200 or any(abs(x) > f.max_daily_move for x in metrics.daily_returns(s)):
            dropped += 1
            continue
        window = [(d, v) for d, v in s if d >= window_start]
        rets = {n: metrics.period_return(s, start[n], end) for n in start}
        monthly = [(m, v) for m, v in metrics.monthly_returns(s) if m != end_month and m > f"{window_start:%Y-%m}"]
        beat, compared = metrics.months_beating(monthly, cdi_m)
        conv = r.get("conv_days") if r.get("conv_days") is not None else r.get("x_conv_days")
        pay = r.get("pay_days") if r.get("pay_days") is not None else r.get("x_pay_days")
        redemption = max(x for x in (conv, pay, 0) if x is not None)
        funds.append(
            {
                "cnpj": format_cnpj(r["cnpj"]),
                "name": (r.get("trade_name") or r["legal_name"]).strip(),
                "legal_name": r["legal_name"],
                "category": r["category"],
                "anbima_class": r["anbima_class"],
                "benchmark": r["benchmark"],
                "manager": r["gestor"],
                "net_assets": r["net_assets"],
                "shareholders": r["shareholders"],
                "return_12m": rets[12],
                "return_24m": rets[24],
                "return_36m": rets[36],
                "return_36m_annual": metrics.annualize(rets[36], 3) if rets[36] is not None else None,
                "pct_cdi_12m": metrics.pct_of_cdi(rets[12], cdi_total[12]),
                "pct_cdi_36m": metrics.pct_of_cdi(rets[36], cdi_total[36]),
                "volatility": metrics.volatility(window),
                "max_drawdown": metrics.max_drawdown(window),
                "months_beat_cdi": beat,
                "months_compared": compared,
                "monthly": [[m, round(v, 6)] for m, v in monthly],
                "admin_fee": _sane_fee(r.get("admin_fee") if r.get("admin_fee") is not None else r.get("x_admin_fee")),
                "perf_fee": _has_perf_fee(r.get("perf_fee_text")) or bool(r.get("x_perf_fee")),
                "min_investment": r.get("min_investment") if r.get("min_investment") is not None else r.get("x_min_investment"),
                "redemption_days": redemption,
                "grace_days": r.get("grace_days"),
                "risk_class": r.get("risk_class"),
                "long_term_tax": r["long_term_tax"],
                "website": r.get("website"),
            }
        )
    log.info("funds ranked: %d (dropped %d with too little or inconsistent data)", len(funds), dropped)
    funds.sort(key=lambda x: (x["category"], -(x["return_36m"] or -9)))
    return end, funds


def collect(cache_dir: Path, today: date, cdi_daily: dict[date, float], f: Filters | None = None) -> dict:
    f = f or Filters()
    universe = load_universe(cache_dir)
    daily = load_daily(cache_dir, today, set(universe["cnpj"].to_list()), f.months)
    lamina = load_lamina(cache_dir, today)
    extrato = load_extrato(cache_dir, today)
    end, funds = compute(universe, daily, lamina, extrato, cdi_daily, f)
    cdi_m = metrics.cdi_monthly(cdi_daily)
    months = sorted({m for fund in funds for m, _ in fund["monthly"]})
    return {
        "end_date": end,
        "filters": {
            "min_net_assets": f.min_net_assets,
            "min_shareholders": f.min_shareholders,
            "months": f.months,
            "public": "Público geral, aberto, não exclusivo, sem previdência",
        },
        "cdi": {
            "return_12m": metrics.cdi_accumulated(cdi_daily, _months_ago(end, 12), end),
            "return_36m": metrics.cdi_accumulated(cdi_daily, _months_ago(end, 36), end),
            "monthly": [[m, cdi_m[m]] for m in months if m in cdi_m],
        },
        "funds": funds,
        "sources": [
            Source(
                id="cvm-inf-diario",
                name="CVM — Informe Diário dos fundos (cotas, patrimônio e cotistas)",
                url=f"{BASE}/DOC/INF_DIARIO/DADOS/",
            ).stamp(end),
            Source(
                id="cvm-cadastro",
                name="CVM — Cadastro de fundos e classes (registro_fundo_classe)",
                url=f"{BASE}/CAD/DADOS/",
            ).stamp(),
            Source(
                id="cvm-lamina",
                name="CVM — Lâmina de informações essenciais (taxas, risco 1 a 5, prazos)",
                url=f"{BASE}/DOC/LAMINA/DADOS/",
            ).stamp(),
            Source(
                id="cvm-extrato",
                name="CVM — Extrato de informações sobre o fundo",
                url=f"{BASE}/DOC/EXTRATO/DADOS/",
            ).stamp(),
        ],
    }
