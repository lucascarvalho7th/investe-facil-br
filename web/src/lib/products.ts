// Catalog of investment types for the "Comparar" filter, mixing fixed rules with live data.
import { banks, funds, indicators, tesouro } from "../data";
import type { Fund, Source } from "../data/types";
import { num, pct, pctRaw } from "./format";
import { STATIC_SOURCES } from "./staticSources";

export type Risk = "baixo" | "médio" | "alto";
export type Liquidity = "imediata" | "dias" | "vencimento";

export const RISK_ORDER: Risk[] = ["baixo", "médio", "alto"];
export const LIQ_ORDER: Liquidity[] = ["imediata", "dias", "vencimento"];

export const LIQ_LABEL: Record<Liquidity, string> = {
  imediata: "Resgate no mesmo dia ou no dia seguinte",
  dias: "Resgate em alguns dias (D+2 a D+30 ou mais)",
  vencimento: "Dinheiro preso até a carência / vencimento",
};

export interface Product {
  id: string;
  name: string;
  group: "Renda fixa" | "Fundos" | "Bolsa";
  what: string;
  liquidity: Liquidity;
  liquidityText: string;
  risk: Risk;
  riskText: string;
  guarantee: "FGC" | "Tesouro Nacional" | "Nenhuma";
  guaranteeText: string;
  irExempt: boolean;
  taxText: string;
  returnText: string; // live where possible
  returnSource?: Source;
  terms: string[]; // glossary ids
  page?: string; // route with details
  minimum: string;
}

const best = (pred: (o: { liquidity: string; product: string }) => boolean) => {
  let top: { rate: number; bank: string; max: boolean } | null = null;
  for (const b of banks.banks)
    for (const o of b.offers)
      if (pred(o) && !o.conditions && (!top || o.rate_pct_cdi > top.rate)) top = { rate: o.rate_pct_cdi, bank: b.bank, max: o.rate_is_max };
  return top;
};

const bond = (index: string) => tesouro.bonds.filter((b) => b.index === index && !b.name.includes("Juros") && !b.name.includes("Renda+") && !b.name.includes("Educa+"));

function median(xs: number[]): number | null {
  const s = xs.filter((x) => Number.isFinite(x)).sort((a, b) => a - b);
  if (!s.length) return null;
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

/** Risk level shown for funds: computed from 36-month volatility (documented on the Fontes page). */
export function fundRisk(f: Pick<Fund, "volatility">): Risk {
  const v = f.volatility ?? 1;
  if (v < 0.015) return "baixo";
  if (v < 0.08) return "médio";
  return "alto";
}

export const FUND_RISK_RULE = "Baixo: volatilidade < 1,5% a.a. · Médio: 1,5% a 8% a.a. · Alto: > 8% a.a. (36 meses)";

const bankSource = (bank: string): Source | undefined => {
  const b = banks.banks.find((x) => x.bank === bank);
  return b ? { id: `bank-${bank}`, name: `${bank} — página pública de investimentos`, url: b.url, fetched_at: b.scraped_at, reference_date: b.scraped_at } : undefined;
};

export function buildProducts(): Product[] {
  const daily = best((o) => o.liquidity.startsWith("diária"));
  const term = best((o) => o.liquidity.startsWith("após carência"));
  const selic = bond("selic")[0];
  const pre = bond("prefixado").sort((a, b) => b.buy_rate - a.buy_rate)[0];
  const ipcaBonds = bond("ipca");
  const ipcaMin = Math.min(...ipcaBonds.map((b) => b.buy_rate));
  const ipcaMax = Math.max(...ipcaBonds.map((b) => b.buy_rate));
  const rfLow = funds.funds.filter((f) => f.category === "Renda Fixa" && fundRisk(f) === "baixo");
  const rfMedian = median(rfLow.map((f) => f.pct_cdi_12m ?? NaN));
  const fundsSource = funds.sources[0];

  return [
    {
      id: "poupanca",
      name: "Poupança",
      group: "Renda fixa",
      what: "A conta de poupança do seu banco.",
      liquidity: "imediata",
      liquidityText: "Saque a qualquer hora (mas só rende no “aniversário” mensal)",
      risk: "baixo",
      riskText: "Baixo",
      guarantee: "FGC",
      guaranteeText: "FGC até R$ 250 mil",
      irExempt: true,
      taxText: "Isenta de IR",
      returnText: `${pctRaw(indicators.poupanca.value, 4)} ao mês hoje`,
      returnSource: indicators.poupanca.source,
      terms: ["poupanca", "fgc"],
      minimum: "Qualquer valor",
    },
    {
      id: "cdb-diario",
      name: "CDB/RDB com liquidez diária (caixinhas, cofrinhos)",
      group: "Renda fixa",
      what: "Você empresta para o banco e pode resgatar em qualquer dia.",
      liquidity: "imediata",
      liquidityText: "D+0 na maioria dos bancos",
      risk: "baixo",
      riskText: "Baixo (risco do banco, coberto pelo FGC)",
      guarantee: "FGC",
      guaranteeText: "FGC até R$ 250 mil",
      irExempt: false,
      taxText: "IR regressivo (22,5% → 15%) sobre o lucro",
      returnText: daily ? `Até ${num(daily.rate, 1)}% do CDI (${daily.bank}, sem condições especiais)` : "Varia por banco (veja as ofertas)",
      returnSource: daily ? bankSource(daily.bank) : undefined,
      terms: ["cdb", "rdb", "pct-cdi", "fgc", "ir-regressivo"],
      page: "#/comparar",
      minimum: "A partir de R$ 1 em muitos bancos",
    },
    {
      id: "cdb-prazo",
      name: "CDB com carência / vencimento",
      group: "Renda fixa",
      what: "CDB em que você se compromete a deixar o dinheiro por um prazo, em troca de uma taxa maior.",
      liquidity: "vencimento",
      liquidityText: "Só após a carência (meses ou anos)",
      risk: "baixo",
      riskText: "Baixo (coberto pelo FGC)",
      guarantee: "FGC",
      guaranteeText: "FGC até R$ 250 mil",
      irExempt: false,
      taxText: "IR regressivo (22,5% → 15%) sobre o lucro",
      returnText: term ? `Até ${num(term.rate, 1)}% do CDI (${term.bank})` : "Varia por banco e prazo",
      returnSource: term ? bankSource(term.bank) : undefined,
      terms: ["cdb", "carencia", "fgc"],
      page: "#/comparar",
      minimum: "Varia (R$ 1 a R$ 1.000)",
    },
    {
      id: "lci-lca",
      name: "LCI e LCA",
      group: "Renda fixa",
      what: "Empréstimo ao banco para financiar imóveis (LCI) ou o agronegócio (LCA).",
      liquidity: "vencimento",
      liquidityText: "Carência mínima de meses (definida pelo banco e pelas regras do CMN)",
      risk: "baixo",
      riskText: "Baixo (coberto pelo FGC)",
      guarantee: "FGC",
      guaranteeText: "FGC até R$ 250 mil",
      irExempt: true,
      taxText: "Isentas de IR para pessoa física",
      returnText: "Costumam pagar um % do CDI menor que o CDB, porque não têm IR. Compare usando o simulador.",
      returnSource: STATIC_SOURCES["lei-11033"],
      terms: ["lci", "lca", "fgc"],
      page: "#/simulador",
      minimum: "Varia (R$ 100 a R$ 5.000)",
    },
    {
      id: "tesouro-selic",
      name: "Tesouro Selic",
      group: "Renda fixa",
      what: "Empréstimo ao governo federal que rende a Selic.",
      liquidity: "imediata",
      liquidityText: "Resgate em qualquer dia útil (D+0)",
      risk: "baixo",
      riskText: "O mais baixo do país (garantido pelo governo)",
      guarantee: "Tesouro Nacional",
      guaranteeText: "Tesouro Nacional",
      irExempt: false,
      taxText: "IR regressivo + custódia B3 (isento até R$ 10 mil)",
      returnText: selic ? `Selic + ${pctRaw(selic.buy_rate, 2)} ao ano (${selic.name} ${selic.maturity.slice(0, 4)})` : "Selic",
      returnSource: tesouro.source,
      terms: ["tesouro-selic", "selic", "taxa-custodia"],
      page: "#/simulador",
      minimum: "Cerca de R$ 30 (1% do título)",
    },
    {
      id: "tesouro-prefixado",
      name: "Tesouro Prefixado",
      group: "Renda fixa",
      what: "Empréstimo ao governo com taxa fixa combinada na compra.",
      liquidity: "vencimento",
      liquidityText: "Pode vender todo dia, mas o preço oscila antes do vencimento",
      risk: "médio",
      riskText: "Médio se vender antes (marcação a mercado); baixo levando até o vencimento",
      guarantee: "Tesouro Nacional",
      guaranteeText: "Tesouro Nacional",
      irExempt: false,
      taxText: "IR regressivo + custódia B3",
      returnText: pre ? `${pctRaw(pre.buy_rate, 2)} ao ano (${pre.name} ${pre.maturity.slice(0, 4)})` : "—",
      returnSource: tesouro.source,
      terms: ["tesouro-prefixado", "prefixado", "marcacao-mercado"],
      page: "#/simulador",
      minimum: "Cerca de R$ 30",
    },
    {
      id: "tesouro-ipca",
      name: "Tesouro IPCA+",
      group: "Renda fixa",
      what: "Empréstimo ao governo que paga a inflação + uma taxa fixa.",
      liquidity: "vencimento",
      liquidityText: "Pode vender todo dia, mas o preço oscila bastante antes do vencimento",
      risk: "médio",
      riskText: "Médio se vender antes (marcação a mercado); baixo levando até o vencimento",
      guarantee: "Tesouro Nacional",
      guaranteeText: "Tesouro Nacional",
      irExempt: false,
      taxText: "IR regressivo + custódia B3",
      returnText: ipcaBonds.length ? `IPCA + ${pctRaw(ipcaMin, 2)} a ${pctRaw(ipcaMax, 2)} ao ano` : "—",
      returnSource: tesouro.source,
      terms: ["tesouro-ipca", "ipca", "marcacao-mercado"],
      page: "#/simulador",
      minimum: "Cerca de R$ 30",
    },
    {
      id: "fundo-di",
      name: "Fundos de renda fixa / DI",
      group: "Fundos",
      what: "Um gestor aplica em títulos de renda fixa por você.",
      liquidity: "imediata",
      liquidityText: "Geralmente D+0 ou D+1",
      risk: "baixo",
      riskText: "Baixo a médio (depende dos títulos; sem FGC)",
      guarantee: "Nenhuma",
      guaranteeText: "Sem FGC",
      irExempt: false,
      taxText: "IR regressivo + come-cotas (maio e novembro)",
      returnText: rfMedian ? `Mediana de ${pct(rfMedian, 0)} do CDI em 12 meses (fundos de risco baixo do ranking)` : "Veja o ranking",
      returnSource: fundsSource,
      terms: ["fundo", "taxa-adm", "come-cotas"],
      page: "#/fundos",
      minimum: "Varia (R$ 1 a R$ 10 mil)",
    },
    {
      id: "fundo-multi",
      name: "Fundos multimercado",
      group: "Fundos",
      what: "O gestor mistura renda fixa, ações, câmbio e outros ativos.",
      liquidity: "dias",
      liquidityText: "De D+1 a D+30 ou mais",
      risk: "médio",
      riskText: "Médio a alto (pode perder dinheiro)",
      guarantee: "Nenhuma",
      guaranteeText: "Sem garantia",
      irExempt: false,
      taxText: "IR regressivo + come-cotas",
      returnText: "Varia muito por fundo — veja o ranking",
      returnSource: fundsSource,
      terms: ["fundo", "taxa-performance", "volatilidade"],
      page: "#/fundos",
      minimum: "Varia",
    },
    {
      id: "fundo-acoes",
      name: "Fundos de ações",
      group: "Fundos",
      what: "O gestor escolhe ações da bolsa por você.",
      liquidity: "dias",
      liquidityText: "Geralmente D+3 a D+30 ou mais",
      risk: "alto",
      riskText: "Alto (oscila como a bolsa)",
      guarantee: "Nenhuma",
      guaranteeText: "Sem garantia",
      irExempt: false,
      taxText: "15% sobre o lucro no resgate, sem come-cotas",
      returnText: "Varia muito — veja o ranking",
      returnSource: fundsSource,
      terms: ["fundo", "acoes", "volatilidade"],
      page: "#/fundos",
      minimum: "Varia",
    },
    {
      id: "etf",
      name: "ETFs (fundos de índice na bolsa)",
      group: "Bolsa",
      what: "Uma cota que copia um índice, como o Ibovespa ou o S&P 500.",
      liquidity: "dias",
      liquidityText: "Venda na bolsa em qualquer dia útil; dinheiro em D+2",
      risk: "alto",
      riskText: "Alto (oscila com o mercado)",
      guarantee: "Nenhuma",
      guaranteeText: "Sem garantia",
      irExempt: false,
      taxText: "15% sobre o lucro na venda (sem isenção de R$ 20 mil)",
      returnText: "Veja o desempenho na página Bolsa",
      returnSource: STATIC_SOURCES["receita-acoes"],
      terms: ["etf", "ibovespa", "b3"],
      page: "#/bolsa",
      minimum: "Preço de 1 cota (de R$ 10 a R$ 400)",
    },
    {
      id: "fii",
      name: "Fundos imobiliários (FIIs)",
      group: "Bolsa",
      what: "Cotas de fundos que alugam imóveis e distribuem renda mensal.",
      liquidity: "dias",
      liquidityText: "Venda na bolsa; dinheiro em D+2",
      risk: "alto",
      riskText: "Médio a alto (preço da cota oscila)",
      guarantee: "Nenhuma",
      guaranteeText: "Sem garantia",
      irExempt: false,
      taxText: "Rendimentos mensais em geral isentos; 20% sobre lucro na venda",
      returnText: "Veja o IFIX (XFIX11) na página Bolsa",
      returnSource: STATIC_SOURCES["receita-acoes"],
      terms: ["fii", "ifix"],
      page: "#/bolsa",
      minimum: "Preço de 1 cota",
    },
    {
      id: "acoes",
      name: "Ações de empresas",
      group: "Bolsa",
      what: "Você vira sócio de uma empresa.",
      liquidity: "dias",
      liquidityText: "Venda na bolsa; dinheiro em D+2",
      risk: "alto",
      riskText: "Alto (uma empresa sozinha pode cair muito)",
      guarantee: "Nenhuma",
      guaranteeText: "Sem garantia",
      irExempt: false,
      taxText: "15% sobre o lucro; isento se vender até R$ 20 mil por mês",
      returnText: "Não mostramos ações individuais (evita parecer recomendação)",
      returnSource: STATIC_SOURCES["receita-acoes"],
      terms: ["acoes", "dividendos"],
      page: "#/bolsa",
      minimum: "Preço de 1 ação (ou fração)",
    },
  ];
}
