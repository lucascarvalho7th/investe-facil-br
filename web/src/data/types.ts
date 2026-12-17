// Shapes of the JSON files written by the Python pipeline (pipeline/investe_data).

export interface Source {
  id: string;
  name: string;
  url: string;
  reference_date?: string | null;
  fetched_at?: string | null;
  note?: string | null;
}

export interface Indicator {
  value: number;
  unit: string;
  label: string;
  date: string;
  source: Source;
}

export interface IndicatorsFile {
  generated_at: string;
  selic: Indicator;
  cdi: Indicator;
  ipca_12m: Indicator;
  poupanca: Indicator;
  history: { months: string[]; cdi: number[]; ipca: (number | null)[]; sources: Source[] };
  focus?: {
    ipca: { year: number; median: number }[];
    selic: { year: number; median: number }[];
    survey_date: string;
    source: Source;
  };
}

export interface Bond {
  name: string;
  maturity: string;
  base_date: string;
  buy_rate: number;
  sell_rate: number;
  buy_price: number;
  sell_price: number;
  index: "selic" | "prefixado" | "ipca" | "outro";
  description: string;
  years_to_maturity: number;
}

export interface TesouroFile {
  generated_at: string;
  base_date: string;
  bonds: Bond[];
  source: Source;
}

export interface Fund {
  cnpj: string;
  name: string;
  legal_name: string;
  category: "Renda Fixa" | "Multimercado" | "Ações" | "Cambial";
  anbima_class: string | null;
  benchmark: string | null;
  manager: string | null;
  net_assets: number;
  shareholders: number;
  return_12m: number | null;
  return_24m: number | null;
  return_36m: number | null;
  return_36m_annual: number | null;
  pct_cdi_12m: number | null;
  pct_cdi_36m: number | null;
  volatility: number | null;
  max_drawdown: number | null;
  months_beat_cdi: number;
  months_compared: number;
  monthly: [string, number][];
  admin_fee: number | null;
  perf_fee: boolean;
  min_investment: number | null;
  redemption_days: number;
  grace_days: number | null;
  risk_class: number | null;
  long_term_tax: boolean;
  website: string | null;
}

export interface FundsFile {
  generated_at: string;
  end_date: string;
  filters: { min_net_assets: number; min_shareholders: number; months: number; public: string };
  cdi: { return_12m: number; return_36m: number; monthly: [string, number][] };
  funds: Fund[];
  sources: Source[];
}

export interface Etf {
  ticker: string;
  index: string;
  description: string;
  group: string;
  pays_income: boolean;
  last_price: number;
  last_date: string;
  first_date: string;
  return_12m: number | null;
  return_36m: number | null;
  return_36m_annual: number | null;
  volatility: number | null;
  max_drawdown: number | null;
  months_beat_cdi: number;
  months_compared: number;
  month_end: [string, number][];
}

export interface EtfsFile {
  generated_at: string;
  end_date: string;
  cdi: { return_12m: number; return_36m: number };
  etfs: Etf[];
  source: Source;
}

export interface Offer {
  product: string;
  rate_pct_cdi: number;
  liquidity: string;
  min_investment: number | null;
  rate_is_max: boolean;
  conditions: string | null;
  fgc: boolean;
  ir_exempt: boolean;
}

export interface BankResult {
  bank: string;
  kind: "digital" | "tradicional";
  url: string;
  status: "ok" | "blocked" | "failed" | "no_rates" | "stale" | "pending";
  reason: string | null;
  scraped_at: string | null;
  checked_at: string | null;
  offers: Offer[];
}

export interface BanksFile {
  generated_at: string;
  banks: BankResult[];
  note: string;
}
