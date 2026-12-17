"""Tesouro Direto: current rates and prices of the bonds on sale, from Tesouro Transparente open data."""

from __future__ import annotations

import csv
import io
from datetime import date, datetime
from pathlib import Path

from . import http
from .output import Source

CSV_URL = (
    "https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/"
    "resource/796d2059-14e9-44e3-80c9-2d9e30b405c1/download/PrecoTaxaTesouroDireto.csv"
)
DATASET_URL = "https://www.tesourotransparente.gov.br/ckan/dataset/taxas-dos-titulos-ofertados-pelo-tesouro-direto"

# What each bond pays, in plain words, and how it is indexed.
KINDS = {
    "Tesouro Selic": ("selic", "Rende a taxa Selic + um pequeno adicional"),
    "Tesouro Prefixado": ("prefixado", "Taxa fixa combinada na compra"),
    "Tesouro Prefixado com Juros Semestrais": ("prefixado", "Taxa fixa, paga juros a cada 6 meses"),
    "Tesouro IPCA+": ("ipca", "Inflação (IPCA) + taxa fixa"),
    "Tesouro IPCA+ com Juros Semestrais": ("ipca", "Inflação (IPCA) + taxa fixa, paga juros a cada 6 meses"),
    "Tesouro Renda+ Aposentadoria Extra": ("ipca", "Inflação + taxa fixa, paga renda mensal por 20 anos"),
    "Tesouro Educa+": ("ipca", "Inflação + taxa fixa, paga renda mensal por 5 anos (educação)"),
    "Tesouro IGPM+ com Juros Semestrais": ("igpm", "IGP-M + taxa fixa (não é mais vendido)"),
}


def _num(s: str) -> float:
    return float(s.replace(".", "").replace(",", ".")) if s else 0.0


def parse(text: str) -> tuple[date, list[dict]]:
    """Keep only the latest base date and bonds that can be bought (purchase rate/price > 0)."""
    rows = list(csv.DictReader(io.StringIO(text), delimiter=";"))
    parsed = []
    for r in rows:
        parsed.append(
            {
                "name": r["Tipo Titulo"].strip(),
                "maturity": datetime.strptime(r["Data Vencimento"], "%d/%m/%Y").date(),
                "base_date": datetime.strptime(r["Data Base"], "%d/%m/%Y").date(),
                "buy_rate": _num(r["Taxa Compra Manha"]),
                "sell_rate": _num(r["Taxa Venda Manha"]),
                "buy_price": _num(r["PU Compra Manha"]),
                "sell_price": _num(r["PU Venda Manha"]),
            }
        )
    last = max(p["base_date"] for p in parsed)
    bonds = []
    for p in parsed:
        if p["base_date"] != last or p["buy_price"] <= 0 or p["maturity"] <= last or "IGPM" in p["name"]:
            continue
        kind, desc = KINDS.get(p["name"], ("outro", ""))
        bonds.append({**p, "index": kind, "description": desc, "years_to_maturity": (p["maturity"] - last).days / 365.25})
    bonds.sort(key=lambda b: (b["index"], b["maturity"]))
    return last, bonds


def collect(cache_dir: Path) -> dict:
    path = http.download_cached(CSV_URL, cache_dir / "tesouro" / "PrecoTaxaTesouroDireto.csv", max_age_hours=12)
    base_date, bonds = parse(path.read_text(encoding="latin-1"))
    source = Source(
        id="tesouro-transparente",
        name="Tesouro Nacional — Tesouro Transparente (preços e taxas dos títulos do Tesouro Direto)",
        url=DATASET_URL,
        note="Taxas de compra da manhã; o investidor paga a taxa de compra.",
    ).stamp(base_date)
    return {"base_date": base_date, "bonds": bonds, "source": source}
