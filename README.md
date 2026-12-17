# investe-facil-br

**An open-source, local, beginner-friendly guide to investing in Brazil — built on official public data, with the source of every number.**

> 🇧🇷 **Resumo em português** — veja a [seção em português](#resumo-em-português) no fim deste arquivo.

![Home page](docs/home.png)

`investe-facil-br` is a single HTML page you build on your own computer and open with a double click (no server, no hosting, works offline).
It is written for people who know nothing about investing — every acronym is explained on hover, and every figure has an ⓘ badge saying
where it came from and when it was collected. It is aimed at people comfortable with a terminal (clone, run two commands).

**It is educational, not investment advice.** In Brazil, recommending investments is a regulated activity
([CVM Resolution 20/2021](https://conteudo.cvm.gov.br/legislacao/resolucoes/resol020.html)). The site shows data and explains concepts; it never tells
anyone what to buy.

## Features

| Page | What it does |
|---|---|
| **Início** | Today's Selic, CDI, inflation (IPCA) and savings rate; CDI vs. inflation chart; market expectations (Focus survey). |
| **Passo a passo** | 8-step journey: budget & expensive debt → emergency fund → goals → profile → fixed income → funds → stock market → monthly investing & taxes. Checklist saved in `localStorage`. |
| **Meu perfil** | 7-question investor-profile quiz (conservative / moderate / aggressive) with an example split by *type* of investment. |
| **Simulador** | Monthly contributions over 1–30 years: savings vs. CDB vs. LCI/LCA vs. Tesouro Selic/IPCA+/Prefixado, with regressive income tax per contribution, custody fees and inflation-adjusted values. |
| **Comparar e filtrar** | Filter 13 investment types by liquidity, risk, guarantee (FGC / National Treasury) and tax exemption; bank rates scraped from public pages; Tesouro Direto bonds on sale. |
| **Ranking de fundos** | ~1,000 open, retail mutual funds from CVM data, 36 months of daily quotas: months beating the CDI, % of CDI, volatility, max drawdown, fees, redemption days. |
| **Bolsa e ETFs** | Index ETFs (Ibovespa, small caps, dividends, S&P 500, real-estate funds, gold) vs. the CDI. No individual stocks, on purpose. |
| **Glossário** | 55+ terms explained in plain Portuguese. |
| **Fontes e método** | Every source with dates, scraper status per bank, and how each number is calculated. |

<p float="left">
  <img src="docs/simulator.png" width="49%" alt="Simulator" />
  <img src="docs/funds.png" width="49%" alt="Fund ranking" />
</p>

## Quick start

Requirements: **Python 3.11+** and **Node.js 20+**.

```bash
git clone https://github.com/lucascarvalho7th/investe-facil-br.git
cd investe-facil-br
```

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r pipeline/requirements.txt
```

```bash
python update.py
```

```bash
cd web && npm install && npm run build
```

Then open `web/dist/index.html` in your browser. That single file contains the whole site and its data.

The first `python update.py` downloads about 1 GB (CVM daily fund reports and B3 yearly quote files) into `.cache/`; it takes a few minutes.
Later runs only download what changed. To refresh just part of the data:

```bash
python update.py --only banks indicators
```

During development, `npm run dev` serves the site with hot reload.

## Data sources

| Data | Source | Notes |
|---|---|---|
| Selic, CDI, IPCA, savings | [Banco Central — SGS API](https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados/ultimos/10?formato=json) (series 432, 4389, 12, 13522, 433, 195) | daily |
| Market expectations | [Banco Central — Focus survey (Olinda API)](https://www.bcb.gov.br/publicacoes/focus) | weekly |
| Tesouro Direto bonds | [Tesouro Transparente — prices and rates](https://www.tesourotransparente.gov.br/ckan/dataset/taxas-dos-titulos-ofertados-pelo-tesouro-direto) | morning purchase rates |
| Mutual funds | [CVM open data](https://dados.cvm.gov.br/dados/FI/) — registry, daily reports, lâmina, extrato | 36 months |
| ETFs | [B3 — COTAHIST historical quotes](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/historico/mercado-a-vista/series-historicas/) | closing price, split-adjusted |
| Bank CDB/RDB rates | Public pages of each bank (scraped) | see below |
| Tax, FGC, savings rules | Laws and official pages listed in `web/src/lib/staticSources.ts` | checked manually |

### Bank-rate scraping rules

Scrapers live in `pipeline/investe_data/banks/sites.py`, one class per bank page. They:

- identify themselves honestly (`investe-facil-br/0.1 (+repo URL)`) and check `robots.txt` before fetching;
- make one request per page with a pause between banks, and **never try to get around a block** (403, anti-bot pages);
- record a status per bank (`ok`, `blocked`, `failed`, `no_rates`) with the reason and the time of the attempt;
- when a scrape fails, keep showing the **last good data with its date**, marked as stale.

Today most traditional banks block automated access or only show rates inside their apps; the site says so and lets the user type the rate
they were offered into the simulator.

To add a bank: subclass `TextRateScraper` (regex on page text) or `BankScraper` (custom parsing), add it to `SCRAPERS`, and add a test with a
small HTML fixture in `pipeline/tests/test_parsers.py`.

## Methodology

- **Fund universe:** FIF classes in normal operation, open-ended, not exclusive, for the general public, categories Renda Fixa / Multimercado /
  Ações / Cambial, excluding pension-only funds. Filters: net assets ≥ R$ 50 million, ≥ 500 shareholders, 36 months of quotas.
  Funds with one-day quota moves above 30% are treated as data errors and dropped.
- **Returns** are quota changes (net of management fee, before income tax). **% of CDI** = fund return ÷ CDI accumulated over the same window.
  **Months beating the CDI** counts complete calendar months.
- **Volatility** = standard deviation of daily log returns × √252. **Max drawdown** = largest peak-to-trough fall in the window.
- **Risk level** (didactic): low < 1.5% volatility a year, medium 1.5–8%, high > 8%. When a fund publishes a lâmina, its 1–5 risk score is shown too.
- **Simulator:** monthly compounding at constant rates; "X% of CDI" applies X% to the daily CDI; regressive income tax computed per
  contribution by age; Tesouro custody fee 0.20% a year (Tesouro Selic exempt up to R$ 10k); IOF not included.
- **Product risk/liquidity table** is a simplification for beginners, documented on the *Fontes e método* page.

## Project layout

```
update.py                  # entry point: downloads data, writes web/src/data/generated/*.json
pipeline/investe_data/     # Python: bcb.py, tesouro.py, cvm.py, b3.py, banks/, metrics.py
pipeline/tests/            # pytest (offline; no network needed)
web/                       # Svelte 5 + TypeScript + Vite, built into one HTML file (vite-plugin-singlefile)
web/src/lib/               # finance math (tested with vitest), glossary, journey, quiz, product catalog
```

## Tests

```bash
cd pipeline && pip install -r requirements-dev.txt && pytest
```

```bash
cd web && npm test && npm run check
```

## Acknowledgements

The idea of ranking funds by how consistently they beat the CDI, and the CVM data layout, were studied from
[comparar_fundos_br](https://github.com/rafa-rod/comparar_fundos_br) by Rafael Rodrigues (MIT). This project's code was written from scratch.

## License

[MIT](LICENSE). Data belongs to its publishers (Banco Central, Tesouro Nacional, CVM, B3 and the banks); check each source's terms.

---

## Resumo em português

**investe-facil-br** é um guia de investimentos **open source** para quem **nunca investiu**. Você gera no seu computador um único arquivo
`index.html` e abre com dois cliques — sem servidor, funciona offline.

**O que tem:**

- **Passo a passo** em 8 etapas: organizar o orçamento e sair das dívidas caras, montar a reserva de emergência, definir objetivos, descobrir o
  perfil, renda fixa, fundos, bolsa e aporte mensal.
- **Glossário** com mais de 55 siglas (CDI, Selic, IPCA, FGC, LCI, D+30…) e explicação ao passar o mouse em qualquer termo.
- **Simulador** de aporte mensal: poupança × CDB × LCI/LCA × Tesouro, já com IR regressivo, custódia e inflação.
- **Comparar e filtrar** por liquidez, risco, garantia (FGC/Tesouro) e isenção de IR, com taxas dos bancos coletadas das páginas públicas e
  títulos do Tesouro Direto à venda.
- **Ranking de fundos** com dados da CVM (36 meses): quantas vezes bateu o CDI, volatilidade, queda máxima, taxas e prazo de resgate.
- **Bolsa e ETFs** comparados ao CDI, sem ações individuais.
- **Fonte de cada número:** um ⓘ ao lado de cada valor mostra de onde veio (Banco Central, Tesouro, CVM, B3, site do banco) e a data da coleta.

**Como usar:** instale Python 3.11+ e Node 20+, depois rode na raiz do repositório:

```bash
pip install -r pipeline/requirements.txt && python update.py
```

```bash
cd web && npm install && npm run build
```

e abra `web/dist/index.html`.

**Importante:** conteúdo educativo, **não é recomendação de investimento**. Rentabilidade passada não garante rentabilidade futura. Confira
taxas e condições na instituição antes de investir.
