// Rules and fixed numbers used in the text (tax brackets, FGC limit...), with where they come from.
// These change rarely; if a rule changes, update here and the date in `checked`.
import type { Source } from "../data/types";

export interface StaticSource extends Source {
  checked: string; // when a maintainer last checked the rule (ISO date)
}

export const STATIC_SOURCES: Record<string, StaticSource> = {
  "lei-11033": {
    id: "lei-11033",
    name: "Lei nº 11.033/2004 — tabela regressiva do IR e isenção de LCI/LCA para pessoa física",
    url: "https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/lei/l11033.htm",
    checked: "2026-12-17",
  },
  iof: {
    id: "iof",
    name: "Decreto nº 6.306/2007 — IOF regressivo em resgates antes de 30 dias",
    url: "https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2007/decreto/d6306.htm",
    checked: "2026-12-17",
  },
  fgc: {
    id: "fgc",
    name: "FGC — Fundo Garantidor de Créditos: limite de R$ 250 mil por CPF e instituição",
    url: "https://www.fgc.org.br/garantia-fgc/sobre-a-garantia-fgc",
    checked: "2026-12-17",
  },
  "lei-poupanca": {
    id: "lei-poupanca",
    name: "Lei nº 12.703/2012 — regra de rendimento da poupança",
    url: "https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2012/lei/l12703.htm",
    checked: "2026-12-17",
  },
  "tesouro-direto": {
    id: "tesouro-direto",
    name: "Tesouro Direto — como funciona, taxas e custódia",
    url: "https://www.tesourodireto.com.br/",
    checked: "2026-12-17",
  },
  "cvm-recomendacao": {
    id: "cvm-recomendacao",
    name: "Resolução CVM nº 20/2021 — recomendação de investimento é atividade de analista credenciado",
    url: "https://conteudo.cvm.gov.br/legislacao/resolucoes/resol020.html",
    checked: "2026-12-17",
  },
  "bcb-cidadania": {
    id: "bcb-cidadania",
    name: "Banco Central — Cidadania Financeira (orçamento, dívidas e reserva)",
    url: "https://www.bcb.gov.br/cidadaniafinanceira",
    checked: "2026-12-17",
  },
  "receita-acoes": {
    id: "receita-acoes",
    name: "Receita Federal — tributação de ações, ETFs e FIIs (Perguntas e Respostas IRPF)",
    url: "https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/dirpf",
    checked: "2026-12-17",
  },
  "projeto-classificacao": {
    id: "projeto-classificacao",
    name: "investe-facil-br — classificação didática de risco e liquidez (critérios explicados na página Fontes)",
    url: "https://github.com/lucascarvalho7th/investe-facil-br#methodology",
    checked: "2026-12-17",
  },
};
