// Glossário: every term is explained for someone who never invested.
// `see` links related terms; `source` (optional) is an id from staticSources.ts.

export interface Term {
  id: string;
  term: string;
  full?: string; // what the acronym stands for
  short: string; // one-line tooltip
  long?: string; // longer explanation on the glossary page
  see?: string[];
  source?: string;
}

export const GLOSSARY: Term[] = [
  {
    id: "selic",
    term: "Selic",
    full: "Sistema Especial de Liquidação e de Custódia",
    short: "A taxa básica de juros do Brasil, definida pelo Banco Central. Quase todo investimento de renda fixa anda junto com ela.",
    long: "Quando a Selic sobe, a renda fixa passa a pagar mais e os empréstimos ficam mais caros; quando cai, acontece o contrário. A meta é decidida a cada 45 dias pelo Copom.",
    see: ["copom", "cdi"],
  },
  {
    id: "copom",
    term: "Copom",
    full: "Comitê de Política Monetária",
    short: "Grupo do Banco Central que se reúne a cada 45 dias para decidir a meta da Selic.",
    see: ["selic"],
  },
  {
    id: "cdi",
    term: "CDI",
    full: "Certificado de Depósito Interbancário",
    short: "Taxa que os bancos usam para emprestar dinheiro entre si. Fica quase igual à Selic e é a régua da renda fixa: “100% do CDI”.",
    long: "Quando um banco diz que um CDB paga “110% do CDI”, ele promete 110% do que o CDI render no período. O CDI é a referência para comparar investimentos de renda fixa e fundos.",
    see: ["selic", "pct-cdi"],
  },
  {
    id: "pct-cdi",
    term: "% do CDI",
    short: "Forma de dizer quanto um investimento rende em relação ao CDI. 100% = igual ao CDI; 90% = rende 10% a menos que o CDI.",
    see: ["cdi", "pos-fixado"],
  },
  {
    id: "ipca",
    term: "IPCA",
    full: "Índice Nacional de Preços ao Consumidor Amplo",
    short: "A inflação oficial do Brasil, medida pelo IBGE. Mostra quanto os preços subiram.",
    long: "Se seu dinheiro rende menos que o IPCA, você perde poder de compra mesmo com o saldo aumentando. Por isso olhamos a rentabilidade real (acima da inflação).",
    see: ["inflacao", "rentabilidade-real", "tesouro-ipca"],
  },
  {
    id: "inflacao",
    term: "Inflação",
    short: "Aumento geral dos preços. Com inflação, o mesmo dinheiro compra menos coisas com o tempo.",
    see: ["ipca"],
  },
  {
    id: "rentabilidade",
    term: "Rentabilidade",
    short: "Quanto o investimento rendeu, em porcentagem, num período. Ex.: 10% em 12 meses.",
    see: ["rentabilidade-real", "juros-compostos"],
  },
  {
    id: "rentabilidade-real",
    term: "Rentabilidade real",
    short: "O quanto você ganhou acima da inflação: o aumento de verdade no seu poder de compra.",
    see: ["ipca"],
  },
  {
    id: "juros-compostos",
    term: "Juros compostos",
    short: "Juros sobre juros: o rendimento de cada mês passa a render também. É o que faz o dinheiro crescer mais rápido com o tempo.",
  },
  {
    id: "renda-fixa",
    term: "Renda fixa",
    short: "Investimentos em que você empresta dinheiro (ao governo ou a um banco) e as regras de rendimento são combinadas na hora da aplicação.",
    see: ["pos-fixado", "prefixado", "hibrido"],
  },
  {
    id: "renda-variavel",
    term: "Renda variável",
    short: "Investimentos sem rendimento combinado, como ações e fundos imobiliários. Podem ganhar muito ou perder valor.",
    see: ["acoes", "etf", "fii"],
  },
  {
    id: "pos-fixado",
    term: "Pós-fixado",
    short: "Rendimento que acompanha um índice (geralmente CDI ou Selic). Você só sabe quanto rendeu depois.",
    see: ["cdi", "tesouro-selic"],
  },
  {
    id: "prefixado",
    term: "Prefixado",
    short: "Rendimento fixo combinado na compra (ex.: 13% ao ano). Bom se os juros caírem; ruim se a inflação disparar.",
    see: ["tesouro-prefixado", "marcacao-mercado"],
  },
  {
    id: "hibrido",
    term: "Híbrido (IPCA+)",
    short: "Paga a inflação mais uma taxa fixa (ex.: IPCA + 7%). Protege o poder de compra no longo prazo.",
    see: ["tesouro-ipca"],
  },
  {
    id: "liquidez",
    term: "Liquidez",
    short: "A rapidez para transformar o investimento em dinheiro na conta, sem perder valor.",
    long: "Liquidez diária significa que você pode resgatar em qualquer dia útil. Investimentos com carência ou vencimento prendem o dinheiro por um tempo.",
    see: ["d-mais", "carencia", "vencimento"],
  },
  {
    id: "d-mais",
    term: "D+0, D+1, D+30…",
    short: "Quantos dias úteis depois do pedido de resgate o dinheiro cai na conta. D+0 = no mesmo dia; D+30 = 30 dias depois.",
    see: ["liquidez"],
  },
  {
    id: "carencia",
    term: "Carência",
    short: "Prazo mínimo em que o dinheiro fica preso antes de você poder resgatar.",
    see: ["liquidez", "vencimento"],
  },
  {
    id: "vencimento",
    term: "Vencimento",
    short: "Data em que o investimento termina e o dinheiro, com os rendimentos, volta para você.",
  },
  {
    id: "marcacao-mercado",
    term: "Marcação a mercado",
    short: "O preço de títulos como Tesouro Prefixado e IPCA+ muda todo dia. Se vender antes do vencimento, pode ganhar ou perder em relação ao combinado.",
    long: "Se você levar o título até o vencimento, recebe exatamente a taxa contratada. A oscilação só importa se precisar vender antes.",
    see: ["tesouro-prefixado", "tesouro-ipca"],
  },
  {
    id: "volatilidade",
    term: "Volatilidade",
    short: "Quanto o valor do investimento sobe e desce. Quanto maior, mais “montanha-russa” e maior o risco.",
    long: "Aqui ela é calculada como o desvio-padrão dos retornos diários, anualizado, nos últimos 36 meses. Fundos DI costumam ter menos de 1% ao ano; fundos de ações, mais de 15%.",
    see: ["risco", "drawdown"],
  },
  {
    id: "drawdown",
    term: "Queda máxima",
    short: "A maior queda do investimento, de um pico até o fundo seguinte, no período. Mostra o “pior momento” de quem investiu.",
    see: ["volatilidade"],
  },
  {
    id: "risco",
    term: "Risco",
    short: "A chance de o investimento render menos do que você esperava, ou até perder dinheiro.",
    long: "Há risco de mercado (preço oscilar), de crédito (quem pegou seu dinheiro não pagar) e de liquidez (não conseguir resgatar quando precisa).",
    see: ["volatilidade", "risco-credito", "fgc"],
  },
  {
    id: "risco-credito",
    term: "Risco de crédito",
    short: "O risco de quem recebeu seu dinheiro emprestado (um banco ou empresa) não conseguir pagar de volta.",
    see: ["fgc"],
  },
  {
    id: "fgc",
    term: "FGC",
    full: "Fundo Garantidor de Créditos",
    short: "Seguro que devolve até R$ 250 mil por CPF e por banco se o banco quebrar. Cobre poupança, CDB, RDB, LCI e LCA.",
    long: "Há também um teto de R$ 1 milhão por CPF a cada 4 anos, somando todos os bancos. Fundos de investimento, Tesouro Direto e ações não são cobertos pelo FGC (o Tesouro é garantido pelo governo federal).",
    source: "fgc",
  },
  {
    id: "poupanca",
    term: "Poupança",
    short: "A aplicação mais conhecida: rende 0,5% ao mês + TR quando a Selic está acima de 8,5% ao ano. Isenta de IR, mas costuma render menos que o CDI.",
    source: "lei-poupanca",
  },
  {
    id: "cdb",
    term: "CDB",
    full: "Certificado de Depósito Bancário",
    short: "Você empresta dinheiro para um banco e ele te paga juros. Coberto pelo FGC. Tem IR.",
    see: ["rdb", "fgc", "ir-regressivo"],
  },
  {
    id: "rdb",
    term: "RDB",
    full: "Recibo de Depósito Bancário",
    short: "Parecido com o CDB, mas não pode ser vendido para outra pessoa. É o que está por trás de várias “caixinhas”. Coberto pelo FGC.",
    see: ["cdb"],
  },
  {
    id: "lci",
    term: "LCI",
    full: "Letra de Crédito Imobiliário",
    short: "Empréstimo a um banco para financiar imóveis. Isenta de IR para pessoa física e coberta pelo FGC, mas tem carência.",
    see: ["lca", "fgc"],
    source: "lei-11033",
  },
  {
    id: "lca",
    term: "LCA",
    full: "Letra de Crédito do Agronegócio",
    short: "Igual à LCI, mas o dinheiro financia o agronegócio. Isenta de IR para pessoa física e coberta pelo FGC.",
    see: ["lci"],
    source: "lei-11033",
  },
  {
    id: "tesouro-direto",
    term: "Tesouro Direto",
    short: "Programa do governo para pessoas comprarem títulos públicos pela internet, a partir de cerca de R$ 30. Garantido pelo Tesouro Nacional.",
    see: ["tesouro-selic", "tesouro-ipca", "tesouro-prefixado"],
    source: "tesouro-direto",
  },
  {
    id: "tesouro-selic",
    term: "Tesouro Selic",
    short: "Título público que rende a Selic. Quase não oscila e pode ser resgatado em qualquer dia útil: bom para reserva de emergência.",
    see: ["selic", "reserva-emergencia"],
  },
  {
    id: "tesouro-ipca",
    term: "Tesouro IPCA+",
    short: "Título público que paga a inflação + uma taxa fixa. Bom para objetivos de longo prazo, como aposentadoria.",
    see: ["ipca", "marcacao-mercado"],
  },
  {
    id: "tesouro-prefixado",
    term: "Tesouro Prefixado",
    short: "Título público com taxa fixa já combinada. Você sabe exatamente quanto vai receber no vencimento.",
    see: ["prefixado", "marcacao-mercado"],
  },
  {
    id: "taxa-custodia",
    term: "Taxa de custódia",
    short: "Taxa cobrada pela B3 para guardar seus títulos do Tesouro Direto: 0,20% ao ano sobre o saldo (o Tesouro Selic é isento até R$ 10 mil).",
    source: "tesouro-direto",
  },
  {
    id: "ir-regressivo",
    term: "IR regressivo",
    short: "O imposto de renda da renda fixa e dos fundos cai quanto mais tempo o dinheiro fica aplicado: de 22,5% (até 180 dias) a 15% (mais de 2 anos). Incide só sobre o lucro.",
    source: "lei-11033",
  },
  {
    id: "iof",
    term: "IOF",
    full: "Imposto sobre Operações Financeiras",
    short: "Imposto que só aparece se você resgatar em menos de 30 dias. Começa alto e zera no 30º dia.",
    source: "iof",
  },
  {
    id: "come-cotas",
    term: "Come-cotas",
    short: "Antecipação do IR que fundos de renda fixa e multimercado cobram em maio e novembro, diminuindo a quantidade de cotas.",
    see: ["fundo"],
  },
  {
    id: "fundo",
    term: "Fundo de investimento",
    short: "Um “condomínio” de investidores: todos juntam dinheiro e um gestor profissional decide onde aplicar. Você compra cotas.",
    see: ["cota", "taxa-adm", "gestor"],
  },
  {
    id: "cota",
    term: "Cota",
    short: "Um pedacinho do fundo. O valor da cota sobe ou desce conforme os investimentos do fundo.",
  },
  {
    id: "gestor",
    term: "Gestor",
    short: "A empresa que decide em que o fundo investe.",
  },
  {
    id: "pl",
    term: "Patrimônio líquido (PL)",
    short: "O tamanho do fundo: a soma do dinheiro de todos os cotistas.",
  },
  {
    id: "taxa-adm",
    term: "Taxa de administração",
    short: "Quanto o fundo cobra por ano, já descontado da cota. Em fundos DI, taxas acima de 0,5% a.a. costumam comer boa parte do rendimento.",
  },
  {
    id: "taxa-performance",
    term: "Taxa de performance",
    short: "Cobrança extra quando o fundo rende acima de um índice de referência (ex.: 20% do que passar do CDI).",
  },
  {
    id: "benchmark",
    term: "Benchmark",
    short: "O índice que um investimento tenta acompanhar ou superar, como o CDI ou o Ibovespa.",
  },
  {
    id: "cnpj",
    term: "CNPJ do fundo",
    short: "O “documento” do fundo. Use para pesquisar o fundo no site da CVM ou da sua corretora.",
  },
  {
    id: "acoes",
    term: "Ações",
    short: "Pedacinhos de uma empresa. Você ganha se a empresa crescer e com dividendos, mas o preço oscila muito.",
    see: ["dividendos", "ibovespa"],
  },
  {
    id: "dividendos",
    term: "Dividendos",
    short: "Parte do lucro que a empresa distribui aos acionistas, em dinheiro.",
  },
  {
    id: "ibovespa",
    term: "Ibovespa",
    short: "O principal índice da bolsa brasileira: uma “cesta” com as ações mais negociadas. Mostra se a bolsa subiu ou caiu.",
  },
  {
    id: "etf",
    term: "ETF",
    full: "Exchange Traded Fund (fundo de índice)",
    short: "Fundo negociado na bolsa que copia um índice, como o Ibovespa. Com uma compra você tem um pedaço de dezenas de empresas.",
    see: ["ibovespa"],
  },
  {
    id: "fii",
    term: "FII",
    full: "Fundo de Investimento Imobiliário",
    short: "Fundo negociado na bolsa que investe em imóveis ou títulos imobiliários e distribui aluguéis todo mês, em geral isentos de IR.",
    see: ["ifix"],
  },
  {
    id: "ifix",
    term: "IFIX",
    short: "Índice que mostra o desempenho médio dos fundos imobiliários negociados na B3.",
  },
  {
    id: "b3",
    term: "B3",
    short: "A bolsa de valores do Brasil, onde são negociadas ações, ETFs e FIIs. Também guarda os títulos do Tesouro Direto.",
  },
  {
    id: "cvm",
    term: "CVM",
    full: "Comissão de Valores Mobiliários",
    short: "Órgão do governo que fiscaliza fundos, corretoras e a bolsa. Os dados de fundos deste site vêm dela.",
  },
  {
    id: "anbima",
    term: "ANBIMA",
    short: "Associação das instituições do mercado financeiro. Cria índices (como o IMA-B) e classifica os fundos.",
  },
  {
    id: "corretora",
    term: "Corretora",
    short: "Instituição pela qual você compra investimentos (Tesouro, CDB de vários bancos, fundos, ações). Muitas não cobram taxa.",
  },
  {
    id: "reserva-emergencia",
    term: "Reserva de emergência",
    short: "Dinheiro guardado para imprevistos (perder o emprego, saúde, conserto). Costuma-se sugerir de 3 a 6 meses dos seus gastos, em algo seguro e com liquidez diária.",
    see: ["liquidez", "tesouro-selic"],
  },
  {
    id: "diversificacao",
    term: "Diversificação",
    short: "Não colocar todos os ovos na mesma cesta: espalhar o dinheiro em investimentos diferentes para reduzir o risco.",
  },
  {
    id: "perfil",
    term: "Perfil de investidor (suitability)",
    short: "Classificação (conservador, moderado ou arrojado) baseada nos seus objetivos, prazo e tolerância a perdas. Bancos e corretoras são obrigados a fazer esse questionário.",
  },
];

export const termById = new Map(GLOSSARY.map((t) => [t.id, t]));
