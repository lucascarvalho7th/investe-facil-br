from datetime import date

from bs4 import BeautifulSoup

from investe_data import banks, tesouro
from investe_data.banks.base import BankResult, parse_rate
from investe_data.banks.sites import NubankCaixinhas, PagBankCDB, PicPayCofrinhos

PAGBANK_HTML = """
<table>
<tr><th></th><th>Rendimento comparado com a poupança</th><th>Carência</th><th>Aplicação Mínima</th></tr>
<tr><td>130% do CDI 3</td><td>229% da poupança</td><td>1 dia⁴</td><td>R$ 500</td></tr>
<tr><td>107% do CDI 5</td><td>201% da poupança</td><td>2 anos⁴</td><td>R$ 500</td></tr>
<tr><td>103% do CDI 5</td><td>192% da poupança</td><td>1 dia⁴</td><td>R$ 1</td></tr>
</table>
"""


def soup(html):
    return BeautifulSoup(html, "html.parser")


def test_parse_rate_ignores_footnotes():
    assert parse_rate("108,5% do CDI 5") == 108.5
    assert parse_rate("sem taxa") is None


def test_pagbank_table():
    offers = PagBankCDB().parse(soup(PAGBANK_HTML), PAGBANK_HTML)
    assert [o.rate_pct_cdi for o in offers] == [130.0, 107.0, 103.0]
    assert offers[0].conditions and "nota 3" in offers[0].conditions  # unusual footnote = special offer
    assert offers[1].liquidity == "após carência de 2 anos"
    assert offers[2].liquidity.startswith("diária")
    assert offers[2].min_investment == 1.0


def test_text_scrapers():
    nu = "<p>Tem rendimento que acompanha 100% do CDI e liquidez imediata</p>"
    assert NubankCaixinhas().parse(soup(nu), nu)[0].rate_pct_cdi == 100.0
    pp = "<p>Nos Cofrinhos do PicPay seu dinheiro pode render até 121% do CDI, todos os dias úteis.</p>"
    offer = PicPayCofrinhos().parse(soup(pp), pp)[0]
    assert offer.rate_pct_cdi == 121.0 and offer.rate_is_max


def test_failed_scrape_keeps_last_good_offers(monkeypatch):
    def fake_run(self):
        return BankResult(bank=self.bank, kind=self.kind, url=self.url, status="blocked", reason="bloqueado")

    monkeypatch.setattr(banks, "SCRAPERS", [PicPayCofrinhos])
    monkeypatch.setattr(banks, "PAUSE_SECONDS", 0)
    monkeypatch.setattr(PicPayCofrinhos, "run", fake_run)
    previous = {"banks": [{"bank": "PicPay", "offers": [{"rate_pct_cdi": 120}], "scraped_at": "2026-12-01T10:00:00-03:00"}]}
    out = banks.collect(previous)["banks"][0]
    assert out["status"] == "stale"
    assert out["offers"] == [{"rate_pct_cdi": 120}]
    assert out["scraped_at"] == "2026-12-01T10:00:00-03:00"


def test_tesouro_keeps_latest_buyable_bonds():
    csv_text = (
        "Tipo Titulo;Data Vencimento;Data Base;Taxa Compra Manha;Taxa Venda Manha;PU Compra Manha;PU Venda Manha;PU Base Manha\n"
        "Tesouro Selic;01/03/2031;15/12/2026;0,10;0,11;20000,00;19990,00;19990,00\n"
        "Tesouro Selic;01/03/2031;16/12/2026;0,11;0,12;20439,45;20420,40;20420,40\n"
        "Tesouro Prefixado;01/01/2026;16/12/2026;0,00;0,00;0,00;999,00;999,00\n"
        "Tesouro IPCA+;15/05/2035;16/12/2026;7,52;7,64;2616,12;2590,47;2590,47\n"
    )
    base, bonds = tesouro.parse(csv_text)
    assert base == date(2026, 12, 16)
    assert [b["name"] for b in bonds] == ["Tesouro IPCA+", "Tesouro Selic"]
    assert bonds[1]["buy_rate"] == 0.11 and bonds[1]["index"] == "selic"
