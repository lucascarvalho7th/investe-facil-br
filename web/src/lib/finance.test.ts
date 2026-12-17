import { describe, expect, it } from "vitest";
import { annualToMonthly, deflate, ipcaPlus, irRate, pctOfCdi, simulate } from "./finance";

describe("IR regressivo", () => {
  it("uses the right bracket", () => {
    expect(irRate(30)).toBe(0.225);
    expect(irRate(181)).toBe(0.2);
    expect(irRate(500)).toBe(0.175);
    expect(irRate(721)).toBe(0.15);
  });
});

describe("rates", () => {
  it("100% do CDI equals the CDI", () => {
    expect(pctOfCdi(0.1365, 1)).toBeCloseTo(0.1365, 10);
  });
  it("110% do CDI is a bit more than 1.1 × CDI", () => {
    const r = pctOfCdi(0.1365, 1.1);
    expect(r).toBeGreaterThan(0.1365 * 1.1);
    expect(r).toBeLessThan(0.16);
  });
  it("IPCA+ compounds inflation and real rate", () => {
    expect(ipcaPlus(0.05, 0.07)).toBeCloseTo(0.1235, 10);
  });
  it("monthly conversion round-trips", () => {
    expect((1 + annualToMonthly(0.12)) ** 12 - 1).toBeCloseTo(0.12, 12);
  });
});

describe("simulate", () => {
  it("single deposit, no tax, grows with compound interest", () => {
    const pts = simulate({ initial: 1000, monthly: 0, months: 12, annualRate: 0.12, taxable: false });
    expect(pts).toHaveLength(13);
    expect(pts[12].gross).toBeCloseTo(1120, 6);
    expect(pts[12].net).toBeCloseTo(1120, 6);
    expect(pts[12].invested).toBe(1000);
  });

  it("taxes gains with the regressive table (15% after 2 years)", () => {
    const pts = simulate({ initial: 1000, monthly: 0, months: 36, annualRate: 0.1, taxable: true });
    const last = pts[36];
    expect(last.tax).toBeCloseTo((last.gross - 1000) * 0.15, 6);
  });

  it("each monthly contribution pays the rate of its own age", () => {
    const pts = simulate({ initial: 0, monthly: 100, months: 3, annualRate: 0.12, taxable: true });
    const last = pts[3];
    expect(last.invested).toBe(300);
    // all lots are younger than 180 days -> 22,5%
    expect(last.tax).toBeCloseTo((last.gross - 300) * 0.225, 6);
  });

  it("custody fee only above the exempt balance", () => {
    const free = simulate({ initial: 5000, monthly: 0, months: 12, annualRate: 0.1, taxable: false, custodyAnnual: 0.002, custodyExemptUpTo: 10000 });
    const noFee = simulate({ initial: 5000, monthly: 0, months: 12, annualRate: 0.1, taxable: false });
    expect(free[12].gross).toBeCloseTo(noFee[12].gross, 6);
    const charged = simulate({ initial: 50000, monthly: 0, months: 12, annualRate: 0.1, taxable: false, custodyAnnual: 0.002 });
    expect(charged[12].gross).toBeLessThan(55000);
  });

  it("deflate brings values to today's money", () => {
    expect(deflate(1100, 12, 0.1)).toBeCloseTo(1000, 6);
  });
});
