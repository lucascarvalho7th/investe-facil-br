"""Building blocks for bank-rate scrapers.

Rules every scraper follows:
* identify ourselves honestly (see http.USER_AGENT) and check robots.txt first;
* never try to get around a block (403, captcha, anti-bot page): record it and move on;
* one request per page, with a pause between banks;
* if a scrape fails, the site keeps showing the last good data with its date.
"""

from __future__ import annotations

import logging
import re
from dataclasses import asdict, dataclass, field

from bs4 import BeautifulSoup

from .. import http
from ..output import now_brt

log = logging.getLogger(__name__)

RATE_RE = re.compile(r"(\d{2,3}(?:,\d{1,2})?)\s?%\s*do\s*CDI", re.IGNORECASE)


def parse_rate(text: str) -> float | None:
    """'108,5% do CDI 5' -> 108.5 (footnote markers after the rate are ignored)."""
    m = RATE_RE.search(text)
    return float(m.group(1).replace(",", ".")) if m else None


@dataclass
class Offer:
    product: str  # CDB, RDB, LCI, LCA, "Caixinha (RDB)"...
    rate_pct_cdi: float  # 105.0 = 105% do CDI
    liquidity: str  # plain words: "diária", "no vencimento (2 anos)"
    min_investment: float | None = None
    rate_is_max: bool = False  # true when the site says "até X%"
    conditions: str | None = None
    fgc: bool = True  # bank deposits (CDB/RDB/LCI/LCA) are covered by the FGC
    ir_exempt: bool = False  # LCI/LCA are income-tax free for individuals


@dataclass
class BankResult:
    bank: str
    kind: str  # "digital" | "tradicional"
    url: str
    status: str = "pending"  # ok | blocked | failed | no_rates | stale
    reason: str | None = None
    scraped_at: str | None = None  # when the offers shown were collected
    checked_at: str | None = None  # when we last tried
    offers: list[Offer] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


class BankScraper:
    bank = ""
    kind = "digital"
    url = ""

    def parse(self, soup: BeautifulSoup, text: str) -> list[Offer]:  # pragma: no cover - abstract
        raise NotImplementedError

    def run(self) -> BankResult:
        result = BankResult(bank=self.bank, kind=self.kind, url=self.url, checked_at=now_brt().isoformat())
        allowed, reason = http.robots_allows(self.url)
        if not allowed:
            result.status, result.reason = "blocked", reason
            return result
        try:
            resp = http.get(self.url, timeout=40, retries=2)
        except http.FetchError as exc:
            msg = str(exc)
            if "HTTP 403" in msg or "HTTP 401" in msg:
                result.status, result.reason = "blocked", "o site recusou o acesso automatizado"
            elif "HTTP 404" in msg:
                result.status, result.reason = "failed", "página não encontrada (o endereço mudou; raspador precisa de ajuste)"
            else:
                result.status, result.reason = "failed", f"falha ao acessar: {msg}"
            return result
        html = resp.text
        soup = BeautifulSoup(html, "html.parser")
        try:
            offers = self.parse(soup, html)
        except Exception as exc:  # layout changed
            log.warning("%s: parser error %s", self.bank, exc)
            result.status, result.reason = "failed", "o layout da página mudou; raspador precisa de ajuste"
            return result
        if not offers:
            result.status, result.reason = "no_rates", "a página não publica taxas (só dentro do app)"
            return result
        result.status, result.offers, result.scraped_at = "ok", offers, result.checked_at
        return result


class TextRateScraper(BankScraper):
    """Finds '<rate>% do CDI' phrases in a page and maps each pattern to an offer."""

    # (regex with one group for the rate, Offer kwargs without rate)
    patterns: list[tuple[str, dict]] = []

    def parse(self, soup: BeautifulSoup, text: str) -> list[Offer]:
        plain = soup.get_text(" ", strip=True)
        offers = []
        for pattern, kwargs in self.patterns:
            m = re.search(pattern, plain, re.IGNORECASE) or re.search(pattern, text, re.IGNORECASE)
            if m:
                offers.append(Offer(rate_pct_cdi=float(m.group(1).replace(",", ".")), **kwargs))
        return offers


class GenericRateScraper(BankScraper):
    """For pages we have not mapped in detail: reports the CDI percentages they publish."""

    product = "CDB"

    def parse(self, soup: BeautifulSoup, text: str) -> list[Offer]:
        plain = soup.get_text(" ", strip=True)
        rates = sorted({float(r.replace(",", ".")) for r in RATE_RE.findall(plain)})
        return [
            Offer(product=self.product, rate_pct_cdi=r, liquidity="ver condições no site", conditions="taxa citada na página")
            for r in rates
            if 50 <= r <= 200
        ]
