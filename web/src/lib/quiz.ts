// Questionário de perfil (educativo). Inspired by the usual suitability questions,
// simplified for beginners. It points to TYPES of investment, never to specific products.

export type Profile = "conservador" | "moderado" | "arrojado";

export interface Question {
  id: string;
  text: string;
  help?: string;
  options: { label: string; points: number; flag?: "sem-reserva" | "dividas" }[];
}

export const QUESTIONS: Question[] = [
  {
    id: "dividas",
    text: "Você tem dívidas caras hoje (cartão de crédito rotativo, cheque especial, empréstimo pessoal)?",
    help: "Os juros dessas dívidas passam de 100% ao ano; nenhum investimento seguro rende isso.",
    options: [
      { label: "Sim", points: 0, flag: "dividas" },
      { label: "Não", points: 1 },
    ],
  },
  {
    id: "reserva",
    text: "Você já tem uma reserva de emergência (3 a 6 meses dos seus gastos guardados)?",
    options: [
      { label: "Ainda não", points: 0, flag: "sem-reserva" },
      { label: "Tenho uma parte", points: 1, flag: "sem-reserva" },
      { label: "Sim, completa", points: 2 },
    ],
  },
  {
    id: "prazo",
    text: "Quando você acha que vai precisar desse dinheiro?",
    options: [
      { label: "Em menos de 1 ano", points: 0 },
      { label: "Entre 1 e 5 anos", points: 2 },
      { label: "Daqui a mais de 5 anos", points: 4 },
    ],
  },
  {
    id: "objetivo",
    text: "Qual frase descreve melhor o seu objetivo?",
    options: [
      { label: "Não perder dinheiro, mesmo que renda pouco", points: 0 },
      { label: "Ganhar da inflação com um pouco de oscilação", points: 2 },
      { label: "Fazer o dinheiro crescer bastante no longo prazo, aceitando sustos", points: 4 },
    ],
  },
  {
    id: "queda",
    text: "Você investiu R$ 1.000 e, em um mês, o saldo caiu para R$ 850. O que você faria?",
    options: [
      { label: "Resgataria tudo na hora", points: 0 },
      { label: "Ficaria preocupado(a), mas esperaria", points: 2 },
      { label: "Manteria ou até aplicaria mais", points: 4 },
    ],
  },
  {
    id: "renda",
    text: "Sua renda mensal é estável?",
    options: [
      { label: "Não, varia bastante ou estou sem renda", points: 0 },
      { label: "Mais ou menos", points: 1 },
      { label: "Sim, recebo o mesmo valor todo mês", points: 2 },
    ],
  },
  {
    id: "experiencia",
    text: "Você já investiu em algo além da poupança?",
    options: [
      { label: "Nunca", points: 0 },
      { label: "Já, em renda fixa (CDB, Tesouro)", points: 1 },
      { label: "Já, em ações ou fundos", points: 2 },
    ],
  },
];

export const MAX_POINTS = QUESTIONS.reduce((s, q) => s + Math.max(...q.options.map((o) => o.points)), 0);

export interface QuizResult {
  profile: Profile;
  points: number;
  flags: Set<string>;
}

export function scoreQuiz(answers: Record<string, number>): QuizResult {
  let points = 0;
  const flags = new Set<string>();
  for (const q of QUESTIONS) {
    const opt = q.options[answers[q.id]];
    if (!opt) continue;
    points += opt.points;
    if (opt.flag) flags.add(opt.flag);
  }
  const share = points / MAX_POINTS;
  let profile: Profile = share < 0.4 ? "conservador" : share < 0.7 ? "moderado" : "arrojado";
  // Short horizon caps the profile: money needed soon should not be in volatile assets.
  if (QUESTIONS[2].options[answers["prazo"]]?.points === 0) profile = "conservador";
  return { profile, points, flags };
}

/** Example split by TYPE of investment, for learning only (not a recommendation). */
export const PROFILE_INFO: Record<Profile, { title: string; text: string; mix: { label: string; share: number; risk: string }[] }> = {
  conservador: {
    title: "Conservador",
    text: "Você prioriza segurança e liquidez. Faz sentido conhecer primeiro a renda fixa pós-fixada (Tesouro Selic, CDBs com liquidez diária coberto pelo FGC) e, para prazos mais longos, títulos atrelados à inflação.",
    mix: [
      { label: "Renda fixa pós-fixada (Selic/CDI)", share: 0.8, risk: "baixo" },
      { label: "Renda fixa atrelada à inflação (IPCA+)", share: 0.2, risk: "médio" },
    ],
  },
  moderado: {
    title: "Moderado",
    text: "Você aceita alguma oscilação para buscar mais retorno. Além da base em renda fixa, pode estudar títulos IPCA+ de longo prazo, fundos multimercado e uma pequena parte em ETFs.",
    mix: [
      { label: "Renda fixa pós-fixada (Selic/CDI)", share: 0.5, risk: "baixo" },
      { label: "Renda fixa atrelada à inflação (IPCA+)", share: 0.25, risk: "médio" },
      { label: "Multimercado", share: 0.1, risk: "médio" },
      { label: "Bolsa via ETFs / FIIs", share: 0.15, risk: "alto" },
    ],
  },
  arrojado: {
    title: "Arrojado",
    text: "Você tem prazo longo e tolera quedas temporárias. Uma parte maior pode ir para bolsa (de preferência diversificada, via ETFs), sem abrir mão da reserva em renda fixa.",
    mix: [
      { label: "Renda fixa pós-fixada (Selic/CDI)", share: 0.3, risk: "baixo" },
      { label: "Renda fixa atrelada à inflação (IPCA+)", share: 0.25, risk: "médio" },
      { label: "Bolsa Brasil via ETFs / FIIs", share: 0.3, risk: "alto" },
      { label: "Bolsa internacional (ETFs)", share: 0.15, risk: "alto" },
    ],
  },
};
