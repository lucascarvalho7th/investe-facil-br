// Simulation math. Rates are fractions per year unless the name says otherwise.

/** Tabela regressiva do IR para renda fixa e fundos (Lei 11.033/2004). */
export const IR_TABLE = [
  { upToDays: 180, rate: 0.225, label: "até 180 dias" },
  { upToDays: 360, rate: 0.2, label: "de 181 a 360 dias" },
  { upToDays: 720, rate: 0.175, label: "de 361 a 720 dias" },
  { upToDays: Infinity, rate: 0.15, label: "acima de 720 dias" },
];

export const irRate = (days: number) => IR_TABLE.find((r) => days <= r.upToDays)!.rate;

export const DAYS_PER_MONTH = 365.25 / 12;

export const annualToMonthly = (annual: number) => (1 + annual) ** (1 / 12) - 1;
export const monthlyToAnnual = (monthly: number) => (1 + monthly) ** 12 - 1;

/** Effective annual rate of "X% do CDI": the percentage applies to the daily CDI rate. */
export function pctOfCdi(cdiAnnual: number, pct: number): number {
  const daily = (1 + cdiAnnual) ** (1 / 252) - 1;
  return (1 + daily * pct) ** 252 - 1;
}

/** Inflation + real rate (Tesouro IPCA+): (1 + IPCA) × (1 + taxa) − 1 */
export const ipcaPlus = (ipcaAnnual: number, realRate: number) => (1 + ipcaAnnual) * (1 + realRate) - 1;

export interface SimInput {
  initial: number;
  monthly: number;
  months: number;
  annualRate: number;
  /** Income tax on gains using the regressive table (false for poupança, LCI/LCA). */
  taxable: boolean;
  /** Yearly custody fee on the balance (e.g. 0.002 = 0,20% a.a. da B3 no Tesouro Direto). */
  custodyAnnual?: number;
  /** Balance free of custody fee (Tesouro Selic: R$ 10 mil). */
  custodyExemptUpTo?: number;
}

export interface SimPoint {
  month: number;
  invested: number;
  gross: number;
  tax: number;
  /** What you would receive if you redeemed everything this month. */
  net: number;
}

/**
 * Month-by-month simulation with one "lot" per contribution, so each lot pays
 * the IR rate of its own age (the regressive table depends on how long the money stayed).
 */
export function simulate(inp: SimInput): SimPoint[] {
  const r = annualToMonthly(inp.annualRate);
  const custodyM = inp.custodyAnnual ? annualToMonthly(inp.custodyAnnual) : 0;
  const lots: { start: number; principal: number; value: number }[] = [];
  const points: SimPoint[] = [];
  let invested = 0;

  const addLot = (month: number, amount: number) => {
    if (amount > 0) {
      lots.push({ start: month, principal: amount, value: amount });
      invested += amount;
    }
  };

  addLot(0, inp.initial);
  for (let m = 0; m <= inp.months; m++) {
    if (m > 0) {
      for (const lot of lots) lot.value *= 1 + r;
      if (custodyM > 0) {
        const total = lots.reduce((s, l) => s + l.value, 0);
        const charged = Math.max(0, total - (inp.custodyExemptUpTo ?? 0));
        const fee = charged * custodyM;
        if (total > 0) for (const lot of lots) lot.value -= fee * (lot.value / total);
      }
    }
    const gross = lots.reduce((s, l) => s + l.value, 0);
    let tax = 0;
    if (inp.taxable) {
      for (const lot of lots) {
        const gain = lot.value - lot.principal;
        if (gain > 0) tax += gain * irRate((m - lot.start) * DAYS_PER_MONTH);
      }
    }
    points.push({ month: m, invested, gross, tax, net: gross - tax });
    if (m < inp.months) addLot(m, inp.monthly);
  }
  return points;
}

/** Value in today's money, removing expected inflation. */
export const deflate = (value: number, month: number, ipcaAnnual: number) =>
  value / (1 + ipcaAnnual) ** (month / 12);
