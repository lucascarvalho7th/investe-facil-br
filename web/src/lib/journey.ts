// The step-by-step journey. Text supports [[termId|label]] (glossary tooltip) and **bold**.

export interface Step {
  id: string;
  title: string;
  summary: string;
  paragraphs: string[];
  checklist: string[];
  links: { label: string; href: string }[];
  sources?: string[]; // ids from staticSources
}

export const STEPS: Step[] = [
  {
    id: "orcamento",
    title: "Organize o orçamento e saia das dívidas caras",
    summary: "Antes de investir, descubra quanto sobra por mês e elimine dívidas com juros altos.",
    paragraphs: [
      "Anote por um mês tudo o que entra e sai. O objetivo é descobrir **quanto sobra** de forma realista — é esse valor que você vai investir todo mês.",
      "Se você tem dívida no cartão de crédito rotativo, cheque especial ou empréstimo pessoal, **pagar essa dívida é o melhor “investimento”**: os juros delas costumam passar de 100% ao ano, enquanto a renda fixa segura rende perto da [[selic|Selic]].",
      "Se não conseguir pagar de uma vez, procure o banco para trocar a dívida cara por uma mais barata (portabilidade ou renegociação).",
    ],
    checklist: ["Anotei meus gastos de um mês", "Sei quanto sobra por mês", "Não tenho dívidas caras (ou tenho um plano para quitar)"],
    links: [{ label: "Ver indicadores de juros de hoje", href: "#/" }],
    sources: ["bcb-cidadania"],
  },
  {
    id: "reserva",
    title: "Monte sua reserva de emergência",
    summary: "Guarde de 3 a 6 meses dos seus gastos em algo seguro e que você possa sacar no mesmo dia.",
    paragraphs: [
      "A [[reserva-emergencia|reserva de emergência]] existe para imprevistos: perder o emprego, um problema de saúde, um conserto. Ela evita que você precise vender um investimento na hora errada ou fazer dívida.",
      "Para a reserva, o que importa é **segurança e [[liquidez|liquidez]]**, não rentabilidade máxima. Bons candidatos: [[tesouro-selic|Tesouro Selic]] e [[cdb|CDB]] ou caixinhas com liquidez diária que rendam pelo menos 100% do [[cdi|CDI]] em banco coberto pelo [[fgc|FGC]].",
      "Evite deixar a reserva na [[poupanca|poupança]] se puder: ela costuma render menos que o CDI.",
    ],
    checklist: ["Calculei meus gastos mensais × 6", "Escolhi onde guardar (liquidez diária)", "Estou guardando todo mês até completar"],
    links: [
      { label: "Comparar opções com liquidez diária", href: "#/comparar" },
      { label: "Simular quanto rende", href: "#/simulador" },
    ],
    sources: ["fgc"],
  },
  {
    id: "objetivos",
    title: "Defina objetivos e prazos",
    summary: "Cada objetivo (viagem, carro, aposentadoria) tem um prazo, e o prazo define o tipo de investimento.",
    paragraphs: [
      "**Curto prazo (até 2 anos):** prefira renda fixa [[pos-fixado|pós-fixada]] com baixa oscilação.",
      "**Médio prazo (2 a 5 anos):** dá para usar CDBs com [[carencia|carência]], [[lci|LCI]]/[[lca|LCA]] e títulos com [[vencimento|vencimento]] próximo da data do objetivo.",
      "**Longo prazo (mais de 5 anos):** faz sentido proteger da inflação com [[tesouro-ipca|Tesouro IPCA+]] e, se o seu perfil permitir, ter uma parte em bolsa via [[etf|ETFs]].",
    ],
    checklist: ["Listei meus objetivos", "Coloquei um valor e uma data em cada um"],
    links: [{ label: "Simular um objetivo", href: "#/simulador" }],
  },
  {
    id: "perfil",
    title: "Descubra seu perfil de investidor",
    summary: "Responda 7 perguntas e veja que tipos de investimento combinam com você.",
    paragraphs: [
      "Seu [[perfil|perfil]] depende do prazo, do objetivo e de como você reage quando o investimento cai. Não existe perfil certo ou errado.",
      "Bancos e corretoras também vão te pedir esse questionário (é obrigatório). O nosso é educativo e indica **tipos** de investimento, não produtos.",
    ],
    checklist: ["Fiz o questionário de perfil"],
    links: [{ label: "Fazer o questionário", href: "#/perfil" }],
  },
  {
    id: "renda-fixa",
    title: "Comece pela renda fixa",
    summary: "Entenda pós-fixado, prefixado e IPCA+ e compare as taxas de hoje.",
    paragraphs: [
      "Na [[renda-fixa|renda fixa]] você empresta dinheiro e as regras são combinadas antes. Os três tipos: [[pos-fixado|pós-fixado]] (acompanha o CDI/Selic), [[prefixado|prefixado]] (taxa fixa) e [[hibrido|híbrido]] (inflação + taxa).",
      "Para comparar um CDB com uma LCI, lembre que o CDB tem [[ir-regressivo|IR]] e a LCI não. Um CDB de 100% do CDI pode render menos que uma LCI de 90% do CDI — o simulador faz essa conta para você.",
      "Títulos prefixados e IPCA+ sofrem [[marcacao-mercado|marcação a mercado]]: só compre se puder esperar até o vencimento.",
    ],
    checklist: ["Entendi a diferença entre pós, pré e IPCA+", "Comparei pelo menos 3 opções no simulador"],
    links: [
      { label: "Ver taxas de hoje", href: "#/comparar" },
      { label: "Simular", href: "#/simulador" },
    ],
    sources: ["lei-11033", "tesouro-direto"],
  },
  {
    id: "fundos",
    title: "Entenda os fundos de investimento",
    summary: "Fundos são práticos, mas taxas e prazos de resgate fazem muita diferença.",
    paragraphs: [
      "Num [[fundo|fundo]], um [[gestor|gestor]] investe por você. Em troca, cobra [[taxa-adm|taxa de administração]] (e às vezes [[taxa-performance|performance]]).",
      "Antes de investir, olhe: quantas vezes o fundo **bateu o CDI** nos últimos 36 meses, a [[volatilidade|volatilidade]], a [[drawdown|queda máxima]], o prazo de resgate ([[d-mais|D+N]]) e a taxa.",
      "Fundos não têm FGC, e os de renda fixa e multimercado sofrem [[come-cotas|come-cotas]] duas vezes por ano.",
    ],
    checklist: ["Sei ler o ranking de fundos", "Entendi taxa de administração e prazo de resgate"],
    links: [{ label: "Abrir o ranking de fundos", href: "#/fundos" }],
  },
  {
    id: "bolsa",
    title: "Conheça a bolsa, com calma",
    summary: "Ações, ETFs e FIIs podem render mais no longo prazo, mas oscilam muito.",
    paragraphs: [
      "Na [[renda-variavel|renda variável]] não há rendimento combinado. Em alguns anos a bolsa cai 20% ou mais — por isso ela é para dinheiro de **longo prazo** e só depois da reserva pronta.",
      "Para começar, a forma mais simples é um [[etf|ETF]]: com uma compra você tem um pedaço de dezenas de empresas (ex.: o [[ibovespa|Ibovespa]]). [[fii|FIIs]] pagam aluguéis mensais, mas o preço da cota também oscila.",
    ],
    checklist: ["Entendi o que é um ETF", "Vi quantas vezes a bolsa bateu o CDI nos últimos 3 anos"],
    links: [{ label: "Ver ETFs e índices", href: "#/bolsa" }],
    sources: ["receita-acoes"],
  },
  {
    id: "mensal",
    title: "Invista todo mês e entenda o imposto",
    summary: "Constância vale mais que acertar o melhor investimento. Automatize e acompanhe.",
    paragraphs: [
      "Programe uma transferência automática no dia em que recebe o salário. Pequenos valores todo mês, com [[juros-compostos|juros compostos]], fazem diferença em alguns anos.",
      "Na renda fixa o [[ir-regressivo|IR]] é descontado automaticamente no resgate e fica menor quanto mais tempo o dinheiro ficar aplicado. Resgates em menos de 30 dias também pagam [[iof|IOF]].",
      "Revise uma vez por ano: seus objetivos mudaram? A reserva continua completa? Não fique trocando de investimento por causa de notícia do dia.",
    ],
    checklist: ["Programei um aporte automático", "Marquei uma revisão anual na agenda"],
    links: [{ label: "Simular aportes mensais", href: "#/simulador" }],
    sources: ["lei-11033", "iof"],
  },
];
