const brlFmt = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const brl0Fmt = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 0 });

/** R$ 1.234,56 */
export const brl = (v: number | null | undefined, decimals = true) =>
  v == null || Number.isNaN(v) ? "—" : (decimals ? brlFmt : brl0Fmt).format(v);

/** R$ 1,2 bi / R$ 350 mi / R$ 12 mil */
export function brlCompact(v: number | null | undefined): string {
  if (v == null) return "—";
  const abs = Math.abs(v);
  const n = (x: number) => x.toLocaleString("pt-BR", { maximumFractionDigits: 1 });
  if (abs >= 1e9) return `R$ ${n(v / 1e9)} bi`;
  if (abs >= 1e6) return `R$ ${n(v / 1e6)} mi`;
  if (abs >= 1e3) return `R$ ${n(v / 1e3)} mil`;
  return brl(v);
}

/** Fraction -> "12,3%" (0.123). Use `signed` to show "+". */
export function pct(v: number | null | undefined, digits = 1, signed = false): string {
  if (v == null || Number.isNaN(v)) return "—";
  const s = (v * 100).toLocaleString("pt-BR", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  return `${signed && v > 0 ? "+" : ""}${s}%`;
}

/** Number already in percent -> "13,75%". */
export const pctRaw = (v: number | null | undefined, digits = 2) =>
  v == null ? "—" : `${v.toLocaleString("pt-BR", { minimumFractionDigits: digits, maximumFractionDigits: digits })}%`;

export const num = (v: number | null | undefined, digits = 0) =>
  v == null ? "—" : v.toLocaleString("pt-BR", { minimumFractionDigits: digits, maximumFractionDigits: digits });

/** "2026-12-16" or ISO datetime -> "16/12/2026" */
export function dateBR(iso: string | null | undefined): string {
  if (!iso) return "—";
  const [y, m, d] = iso.slice(0, 10).split("-");
  return `${d}/${m}/${y}`;
}

/** ISO datetime -> "16/12/2026 às 18:22" */
export function dateTimeBR(iso: string | null | undefined): string {
  if (!iso) return "—";
  const t = iso.slice(11, 16);
  return t ? `${dateBR(iso)} às ${t}` : dateBR(iso);
}

const MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

/** "2026-11" -> "nov/26" */
export function monthLabel(ym: string): string {
  const [y, m] = ym.split("-");
  return `${MONTHS[Number(m) - 1]}/${y.slice(2)}`;
}

/** Days until money is in the account -> "D+0 (no mesmo dia)" */
export function liquidityLabel(days: number): string {
  if (days <= 0) return "D+0 (mesmo dia)";
  if (days === 1) return "D+1 (dia seguinte)";
  return `D+${days}`;
}
