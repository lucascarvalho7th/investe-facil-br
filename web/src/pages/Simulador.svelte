<script lang="ts">
  import { banks, indicators, tesouro } from "../data";
  import type { Bond, Source } from "../data/types";
  import { brl, dateBR, pct, pctRaw } from "../lib/format";
  import { deflate, ipcaPlus, monthlyToAnnual, pctOfCdi, simulate, type SimPoint } from "../lib/finance";
  import { STATIC_SOURCES } from "../lib/staticSources";
  import Disclaimer from "../components/Disclaimer.svelte";
  import LineChart from "../components/LineChart.svelte";
  import SourceBadge from "../components/SourceBadge.svelte";
  import Term from "../components/Term.svelte";

  // ---------- inputs
  let initial = $state(1000);
  let monthly = $state(300);
  let years = $state(5);
  let cdi = $state(indicators.cdi.value);
  const focusNext = indicators.focus?.ipca.find((r) => r.year === new Date().getFullYear() + 1)?.median;
  let ipca = $state(Math.round((focusNext ?? indicators.ipca_12m.value) * 100) / 100);
  let cdbPct = $state(100);
  let lciPct = $state(90);
  let realMoney = $state(false);

  const bestDaily = banks.banks
    .flatMap((b) => b.offers.filter((o) => o.liquidity.startsWith("diária") && !o.conditions).map((o) => ({ ...o, bank: b.bank })))
    .sort((a, b) => b.rate_pct_cdi - a.rate_pct_cdi)[0];

  const months = $derived(Math.round(years * 12));
  /** empty or invalid number fields count as zero instead of breaking the math */
  const safe = (v: number | null | undefined) => (typeof v === "number" && Number.isFinite(v) && v > 0 ? v : 0);
  const plain = (b: Bond) => !/Juros|Renda\+|Educa\+/.test(b.name);
  function closestBond(index: string): Bond | undefined {
    const list = tesouro.bonds.filter((b) => b.index === index && plain(b));
    return list.sort((a, b) => Math.abs(a.years_to_maturity - years) - Math.abs(b.years_to_maturity - years))[0];
  }
  const selicBond = $derived(tesouro.bonds.filter((b) => b.index === "selic").sort((a, b) => a.years_to_maturity - b.years_to_maturity)[0]);
  const preBond = $derived(closestBond("prefixado"));
  const ipcaBond = $derived(closestBond("ipca"));

  interface Option {
    id: string;
    name: string;
    color: string;
    rate: number; // annual, fraction
    rateText: string;
    taxable: boolean;
    custody?: number;
    exempt?: number;
    note: string;
    source?: Source;
    term: string;
    /** fixed-rate bonds: years until maturity (the rate is only guaranteed until then) */
    matures?: { years: number; label: string };
  }

  const options = $derived.by((): Option[] => {
    const c = safe(cdi) / 100;
    const i = (Number.isFinite(ipca) ? ipca : 0) / 100;
    const out: Option[] = [
      {
        id: "poupanca", name: "Poupança", color: "var(--series-1)", term: "poupanca",
        rate: monthlyToAnnual(indicators.poupanca.value / 100),
        rateText: `${pctRaw(indicators.poupanca.value, 4)} ao mês`,
        taxable: false, note: "Taxa atual mantida constante; isenta de IR.", source: indicators.poupanca.source,
      },
      {
        id: "cdb", name: `CDB ${safe(cdbPct)}% do CDI`, color: "var(--series-2)", term: "cdb",
        rate: pctOfCdi(c, safe(cdbPct) / 100), rateText: `${safe(cdbPct)}% de ${pctRaw(safe(cdi))}`,
        taxable: true, note: "IR regressivo por aporte. Coberto pelo FGC.", source: indicators.cdi.source,
      },
      {
        id: "lci", name: `LCI/LCA ${safe(lciPct)}% do CDI`, color: "var(--series-3)", term: "lci",
        rate: pctOfCdi(c, safe(lciPct) / 100), rateText: `${safe(lciPct)}% de ${pctRaw(safe(cdi))}`,
        taxable: false, note: "Isenta de IR para pessoa física. Tem carência.", source: STATIC_SOURCES["lei-11033"],
      },
    ];
    if (selicBond)
      out.push({
        id: "selic", name: "Tesouro Selic", color: "var(--series-4)", term: "tesouro-selic",
        rate: (1 + c) * (1 + selicBond.buy_rate / 100) - 1,
        rateText: `CDI ≈ Selic + ${pctRaw(selicBond.buy_rate)}`,
        taxable: true, custody: 0.002, exempt: 10000,
        note: "IR regressivo + custódia B3 de 0,20% a.a. acima de R$ 10 mil.", source: tesouro.source,
      });
    if (ipcaBond)
      out.push({
        id: "ipca", name: `Tesouro IPCA+ ${ipcaBond.maturity.slice(0, 4)}`, color: "var(--series-5)", term: "tesouro-ipca",
        rate: ipcaPlus(i, ipcaBond.buy_rate / 100),
        rateText: `IPCA ${pctRaw(ipca)} + ${pctRaw(ipcaBond.buy_rate)}`,
        taxable: true, custody: 0.002,
        note: "Supõe levar até o vencimento (vender antes pode dar mais ou menos). Custódia 0,20% a.a.", source: tesouro.source,
        matures: { years: ipcaBond.years_to_maturity, label: ipcaBond.maturity.slice(0, 4) },
      });
    if (preBond)
      out.push({
        id: "pre", name: `Tesouro Prefixado ${preBond.maturity.slice(0, 4)}`, color: "var(--series-6)", term: "tesouro-prefixado",
        rate: preBond.buy_rate / 100, rateText: `${pctRaw(preBond.buy_rate)} ao ano`,
        taxable: true, custody: 0.002,
        note: "Taxa fixa; supõe levar até o vencimento. Custódia 0,20% a.a.", source: tesouro.source,
        matures: { years: preBond.years_to_maturity, label: preBond.maturity.slice(0, 4) },
      });
    return out;
  });

  let selected = $state(["poupanca", "cdb", "lci", "ipca"]);
  function toggle(id: string) {
    if (selected.includes(id)) selected = selected.filter((s) => s !== id);
    else if (selected.length < 4) selected = [...selected, id];
  }

  const results = $derived(
    options.map((o) => {
      const pts = simulate({ initial: safe(initial), monthly: safe(monthly), months, annualRate: o.rate, taxable: o.taxable, custodyAnnual: o.custody, custodyExemptUpTo: o.exempt });
      return { o, pts, last: pts[pts.length - 1] as SimPoint };
    }),
  );
  /** the horizon goes past the bond's maturity: the rate after that is not guaranteed */
  const pastMaturity = (o: Option) => !!o.matures && years > o.matures.years + 0.25;
  // "maior valor" only among options whose rate holds for the whole horizon
  const bestNet = $derived(Math.max(...results.filter((r) => !pastMaturity(r.o)).map((r) => r.last.net)));
  const ipcaRate = $derived((Number.isFinite(ipca) ? ipca : 0) / 100);
  const adj = (v: number, m: number) => (realMoney ? deflate(v, m, ipcaRate) : v);
  /** money put in up to month m; in "today's money" each contribution is deflated by its own date */
  function investedAt(m: number): number {
    if (!realMoney) return safe(initial) + safe(monthly) * m;
    let total = safe(initial);
    for (let k = 0; k < m; k++) total += deflate(safe(monthly), k, ipcaRate);
    return total;
  }

  // chart: one point per month, labels by year
  const labels = $derived(Array.from({ length: months + 1 }, (_, m) => (m % 12 === 0 ? `ano ${m / 12}` : `mês ${m}`)));
  const chartSeries = $derived([
    ...results
      .filter((r) => selected.includes(r.o.id))
      .map((r) => ({ name: r.o.name, color: r.o.color, values: r.pts.map((p) => adj(p.net, p.month)) })),
    { name: "Total investido", color: "var(--series-neutral)", dashed: true, values: results[0].pts.map((p) => investedAt(p.month)) },
  ]);
</script>

<div class="page-head">
  <h1>Simulador de aportes mensais</h1>
  <p>
    Veja quanto seu dinheiro pode virar investindo todo mês, já descontando o <Term id="ir-regressivo">imposto de renda</Term>
    e a <Term id="taxa-custodia">custódia</Term>. As taxas de hoje vêm das fontes oficiais (clique no ⓘ) e você pode ajustar.
  </p>
</div>

<div class="layout">
  <form class="card inputs" onsubmit={(e) => e.preventDefault()}>
    <h3>Seus valores</h3>
    <div class="field"><label for="ini">Valor inicial (R$)</label><input id="ini" class="input num" type="number" min="0" step="100" bind:value={initial} /></div>
    <div class="field"><label for="men">Aporte por mês (R$)</label><input id="men" class="input num" type="number" min="0" step="50" bind:value={monthly} /></div>
    <div class="field">
      <label for="yrs">Prazo: <b>{years} {years === 1 ? "ano" : "anos"}</b></label>
      <input id="yrs" type="range" min="1" max="30" bind:value={years} />
    </div>

    <h3 class="mt">Premissas <span class="tiny">(mantidas constantes)</span></h3>
    <div class="field">
      <label for="cdi"><Term id="cdi">CDI</Term> ao ano (%) <SourceBadge source={indicators.cdi.source} label="CDI" /></label>
      <input id="cdi" class="input num" type="number" step="0.05" bind:value={cdi} />
      <span class="tiny">Hoje: {pctRaw(indicators.cdi.value)}. O Focus projeta Selic de {pctRaw(indicators.focus?.selic[0]?.median ?? null)} no fim de {indicators.focus?.selic[0]?.year ?? "—"}.</span>
    </div>
    <div class="field">
      <label for="ipca"><Term id="ipca">Inflação</Term> ao ano (%) <SourceBadge source={indicators.focus?.source ?? indicators.ipca_12m.source} label="IPCA" /></label>
      <input id="ipca" class="input num" type="number" step="0.05" bind:value={ipca} />
      <span class="tiny">Padrão: mediana do Focus para o próximo ano. Últimos 12 meses: {pctRaw(indicators.ipca_12m.value)}.</span>
    </div>
    <div class="field">
      <label for="cdb">CDB: % do CDI</label>
      <input id="cdb" class="input num" type="number" step="1" min="50" max="200" bind:value={cdbPct} />
      {#if bestDaily}<span class="tiny">Maior oferta com liquidez diária coletada: {bestDaily.rate_pct_cdi.toLocaleString("pt-BR")}% ({bestDaily.bank}).</span>{/if}
    </div>
    <div class="field">
      <label for="lci">LCI/LCA: % do CDI</label>
      <input id="lci" class="input num" type="number" step="1" min="50" max="150" bind:value={lciPct} />
      <span class="tiny">Digite a taxa que o seu banco oferecer.</span>
    </div>
    <label class="toggle"><input type="checkbox" bind:checked={realMoney} /> Mostrar em dinheiro de hoje (descontando a inflação)</label>
  </form>

  <div class="out">
    <div class="card">
      <div class="row">
        <h3 style="margin:0">Valor líquido se resgatar no mês</h3>
        <span class="spacer"></span>
        <span class="tiny">Escolha até 4 opções</span>
      </div>
      <div class="chips">
        {#each options as o}
          <button type="button" class="chip" class:on={selected.includes(o.id)} disabled={!selected.includes(o.id) && selected.length >= 4} onclick={() => toggle(o.id)}>
            <span class="dot" style:background={o.color}></span>{o.name}
          </button>
        {/each}
      </div>
      <LineChart labels={labels} series={chartSeries} yFormat={(v) => brl(v, false)} height={300} />
    </div>

    <div class="card">
      <h3>Resultado em {years} {years === 1 ? "ano" : "anos"} {realMoney ? "(em dinheiro de hoje)" : ""}</h3>
      <p class="small muted">Total investido: <b class="num">{brl(investedAt(months), false)}</b> ({brl(safe(initial), false)} no início + {brl(safe(monthly), false)} por mês).</p>
      <div class="table-wrap">
        <table class="data">
          <thead>
            <tr><th>Opção</th><th>Taxa considerada</th><th class="r">Bruto</th><th class="r">IR</th><th class="r">Você recebe</th><th class="r">Ganho líquido</th></tr>
          </thead>
          <tbody>
            {#each [...results].sort((a, b) => b.last.net - a.last.net) as r}
              <tr class:best={r.last.net === bestNet}>
                <td class="opt"><span class="dot" style:background={r.o.color}></span> <Term id={r.o.term}>{r.o.name}</Term><div class="tiny">{r.o.note}</div>{#if pastMaturity(r.o)}<div class="warnline">⚠ Vence em {r.o.matures!.label}, antes do fim do seu prazo. Depois disso a taxa não está garantida: a conta supõe reinvestir à mesma taxa.</div>{/if}</td>
                <td class="small">{r.o.rateText} <SourceBadge source={r.o.source} /><div class="tiny">≈ {pct(r.o.rate, 2)} ao ano bruto</div></td>
                <td class="r num">{brl(adj(r.last.gross, months), false)}</td>
                <td class="r num">{r.last.tax > 0 ? brl(adj(r.last.tax, months), false) : "isento"}</td>
                <td class="r num"><b>{brl(adj(r.last.net, months), false)}</b>{#if r.last.net === bestNet}<div><span class="pill good">maior valor</span></div>{/if}</td>
                <td class="r num">{brl(adj(r.last.net, months) - investedAt(months), false)}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
      <div class="callout small">
        <strong>Como ler:</strong> “Você recebe” é o valor depois do IR e da custódia. Cada aporte mensal paga a alíquota
        de acordo com o tempo que ficou aplicado (22,5% até 180 dias … 15% acima de 2 anos).
        A simulação supõe taxas constantes; na vida real o CDI e a inflação mudam. Resgates em menos de 30 dias também pagariam
        <Term id="iof">IOF</Term> (não incluído). Taxas do Tesouro de {dateBR(tesouro.base_date)}.
        <SourceBadge source={STATIC_SOURCES["lei-11033"]} label="tabela do IR" />
      </div>
    </div>
  </div>
</div>

<Disclaimer />

<style>
  .layout { display: grid; grid-template-columns: 320px 1fr; gap: 20px; align-items: start; }
  .inputs { display: flex; flex-direction: column; gap: 14px; position: sticky; top: 80px; }
  .inputs h3 { margin: 0; }
  .mt { margin-top: 6px !important; }
  .out { min-width: 0; }
  input[type="range"] { width: 100%; accent-color: var(--accent); }
  .toggle { display: flex; gap: 8px; align-items: flex-start; font-size: 0.9rem; cursor: pointer; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
  .chip { display: inline-flex; gap: 6px; align-items: center; border: 1px solid var(--border); background: var(--surface-2); border-radius: 999px; padding: 5px 12px; cursor: pointer; font-size: 0.85rem; }
  .chip.on { border-color: var(--accent); background: var(--accent-soft); font-weight: 600; }
  .chip:disabled { opacity: 0.45; cursor: not-allowed; }
  .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; }
  tr.best td { background: var(--good-soft); }
  td.opt { min-width: 220px; }
  .warnline { margin-top: 4px; font-size: 0.78rem; color: var(--warn); font-weight: 600; }
  td.num, th.r { white-space: nowrap; }
  .callout { margin-top: 14px; }
  @media (max-width: 960px) { .layout { grid-template-columns: 1fr; } .inputs { position: static; } }
</style>
