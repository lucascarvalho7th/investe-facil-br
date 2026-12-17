"""One scraper per bank page. To add a bank, subclass and register it in SCRAPERS (see README)."""

from __future__ import annotations

import re
from collections import Counter

from bs4 import BeautifulSoup

from .base import BankScraper, GenericRateScraper, Offer, TextRateScraper, parse_rate


def _money(text: str) -> float | None:
    m = re.search(r"R\$\s*([\d.]+(?:,\d{2})?)", text)
    return float(m.group(1).replace(".", "").replace(",", ".")) if m else None


def _clean_term(text: str) -> str:
    return re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹*]+", "", text).strip()


# ------------------------------------------------------------------ digital banks
class PagBankCDB(BankScraper):
    bank = "PagBank"
    url = "https://pagbank.com.br/conta-digital/investimentos/cdb"

    def parse(self, soup: BeautifulSoup, text: str) -> list[Offer]:
        rows = []
        for table in soup.find_all("table"):
            header = " ".join(th.get_text(" ", strip=True) for th in table.find_all(["th", "td"])[:6])
            if "Carência" not in header:
                continue
            for tr in table.find_all("tr")[1:]:
                cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
                rate = parse_rate(cells[0]) if cells else None
                if rate is None or len(cells) < 4:
                    continue
                note = re.search(r"CDI\s*(\d)\s*$", cells[0])
                rows.append((rate, note.group(1) if note else None, _clean_term(cells[2]), _money(cells[3])))
        # Footnotes shared by most rows are general terms; a different one flags a special offer.
        counts = Counter(note for _, note, _, _ in rows).most_common(1)
        common_note = counts[0][0] if counts else None
        offers = []
        for rate, note, term, minimum in rows:
            daily = term.startswith("1 dia")
            offers.append(
                Offer(
                    product="CDB",
                    rate_pct_cdi=rate,
                    liquidity="diária (resgate a qualquer momento)" if daily else f"após carência de {term}",
                    min_investment=minimum,
                    conditions=f"oferta com condições especiais (veja a nota {note} no site)" if note and note != common_note else None,
                )
            )
        return offers


class NubankCaixinhas(TextRateScraper):
    bank = "Nubank"
    url = "https://nubank.com.br/ultravioleta/conta/caixinhas"
    patterns = [
        (
            r"acompanha[m]?\s+(\d{2,3}(?:,\d+)?)%\s*do\s*CDI",
            dict(product="Caixinha (RDB)", liquidity="diária (resgate a qualquer momento)"),
        ),
        (
            r"começando em\s+(\d{2,3}(?:,\d+)?)%\s*do\s*CDI\s+e aumentando",
            dict(
                product="Caixinha com prazo (RDB)",
                liquidity="taxa sobe conforme o prazo escolhido para o resgate",
                conditions="a partir desta taxa; aumenta com o prazo",
            ),
        ),
    ]


class PicPayCofrinhos(TextRateScraper):
    bank = "PicPay"
    url = "https://picpay.com/pt-br/pf/investimentos"
    patterns = [
        (
            r"render até\s+(\d{2,3}(?:,\d+)?)%\s*do\s*CDI",
            dict(
                product="Cofrinho (CDB)",
                liquidity="diária (resgate a qualquer momento)",
                rate_is_max=True,
                conditions="taxa máxima ('até'); a taxa real depende de condições no app",
            ),
        ),
    ]


class C6Bank(GenericRateScraper):
    bank = "C6 Bank"
    url = "https://www.c6bank.com.br/cdb"


class InterCDB(GenericRateScraper):
    bank = "Inter"
    url = "https://inter.co/pra-voce/investimentos/renda-fixa/"


# ------------------------------------------------------------------ traditional banks
class _Traditional(GenericRateScraper):
    kind = "tradicional"


class Itau(_Traditional):
    bank = "Itaú"
    url = "https://www.itau.com.br/investimentos/renda-fixa/cdb"


class Bradesco(_Traditional):
    bank = "Bradesco"
    url = "https://banco.bradesco/html/classic/produtos-servicos/investimentos/cdb.shtm"


class BancoDoBrasil(_Traditional):
    bank = "Banco do Brasil"
    url = "https://www.bb.com.br/site/investimentos/renda-fixa/cdb/"


class Caixa(_Traditional):
    bank = "Caixa"
    url = "https://www.caixa.gov.br/voce/poupanca-e-investimentos/cdb/Paginas/default.aspx"


class Santander(_Traditional):
    bank = "Santander"
    url = "https://www.santander.com.br/investimentos/renda-fixa/cdb"


SCRAPERS: list[type[BankScraper]] = [
    NubankCaixinhas,
    PicPayCofrinhos,
    PagBankCDB,
    InterCDB,
    C6Bank,
    Itau,
    Bradesco,
    BancoDoBrasil,
    Caixa,
    Santander,
]
