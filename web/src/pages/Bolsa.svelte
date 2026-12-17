<script lang="ts">
  import { etfs, funds } from "../data";
  import { brl, dateBR, monthLabel, num, pct } from "../lib/format";
  import { STATIC_SOURCES } from "../lib/staticSources";
  import Disclaimer from "../components/Disclaimer.svelte";
  import LineChart from "../components/LineChart.svelte";
  import SourceBadge from "../components/SourceBadge.svelte";
  import Term from "../components/Term.svelte";

  // fixed color per ETF so a series keeps its color whatever is selected
  const COLORS = ["var(--series-1)", "var(--series-2)", "var(--series-3)", "var(--series-4)", "var(--series-5)", "var(--series-6)"];
  const colorOf = (t: string) => COLORS[etfs.etfs.findIndex((e) => e.ticker === t) % COLORS.length];

  let selected = $state(["BOVA11", "IVVB11"]);
  function toggle(t: string) {
    if (selected.includes(t)) selected = selected.filter((x) => x !== t);
    else if (selected.length < 3) selected = [...selected, t];
  }

  const base = etfs.etfs[0];
  const months = base ? base.month_end.map(([m]) => m) : [];
  const cdiMonthly = new Map(funds.cdi.monthly);
  const cdiIndex = months.map((_, i) => {
    let acc = 100;
    for (let k = 1; k <= i; k++) acc *= 1 + (cdiMonthly.get(months[k]) ?? 0);
    return acc;
  });
  const series = $derived([
    ...etfs.etfs
      .filter((e) => selected.includes(e.ticker))
      .map((e) => {
        const byMonth = new Map(e.month_end);
        const first = byMonth.get(months[0]);
        return { name: e.ticker, color: colorOf(e.ticker), values: months.map((m) => (first && byMonth.has(m) ? (byMonth.get(m)! / first) * 100 : null)) };
      }),
    { name: "CDI", color: "var(--series-neutral)", dashed: true, values: cdiIndex },
  ]);
</script>

<div class="page-head">
  <h1>Bolsa: ações, ETFs e fundos imobiliários</h1>
  <p>
    Na <Term id="renda-variavel">renda variável</Term> não existe rendimento combinado: o preço sobe e desce todo dia. Por isso ela é para
    dinheiro de longo prazo, depois da <Term id="reserva-emergencia">reserva de emergência</Term>. Aqui mostramos só
    <Term id="etf">ETFs</Term> de índices — não listamos ações individuais para não parecer recomendação.
  </p>
</div>

<div class="grid grid-4">
  <div class="card"><h3>📈 Ações</h3><p class="small">Você vira sócio de uma empresa. Ganha com a valorização e com <Term id="dividendos">dividendos</Term>. Uma única empresa pode cair muito.</p></div>
  <div class="card"><h3>🧺 ETFs</h3><p class="small">Uma cota que copia um índice, como o <Term id="ibovespa">Ibovespa</Term>. Com uma compra você tem dezenas de empresas: diversificação automática e taxa baixa.</p></div>
  <div class="card"><h3>🏢 FIIs</h3><p class="small"><Term id="fii">Fundos imobiliários</Term> pagam aluguéis todo mês (em geral isentos de IR), mas o preço da cota também oscila.</p></div>
  <div class="card"><h3>🧾 Imposto</h3><p class="small">Ações: 15% sobre o lucro, isento se vender até R$ 20 mil/mês. ETFs: 15% sem isenção. FIIs: 20% sobre o lucro na venda. <SourceBadge source={STATIC_SOURCES["receita-acoes"]} label="imposto" /></p></div>
</div>

<div class="card mt">
  <div class="row">
    <h3 style="margin:0">R$ 100 investidos há 3 anos <SourceBadge source={etfs.source} label="cotações" /></h3>
    <span class="spacer"></span><span class="tiny">Escolha até 3 ETFs</span>
  </div>
  <p class="small muted">Valor de R$ 100 aplicados no fim de {base ? monthLabel(months[0]) : "—"}, mês a mês, comparado ao CDI (linha tracejada). Preço da cota, sem proventos.</p>
  <div class="chips">
    {#each etfs.etfs as e}
      <button type="button" class="chip" class:on={selected.includes(e.ticker)} disabled={!selected.includes(e.ticker) && selected.length >= 3} onclick={() => toggle(e.ticker)}>
        <span class="dot" style:background={colorOf(e.ticker)}></span>{e.ticker} · {e.index}
      </button>
    {/each}
  </div>
  <LineChart labels={months.map(monthLabel)} {series} yFormat={(v) => brl(v, false)} height={280} />
</div>

<div class="table-wrap card flush mt">
  <table class="data">
    <thead>
      <tr><th>ETF</th><th>O que acompanha</th><th class="r">Cota</th><th class="r">12 meses</th><th class="r">36 meses</th><th class="r">Bateu o CDI</th><th class="r"><Term id="volatilidade">Volatilidade</Term></th><th class="r"><Term id="drawdown">Queda máx.</Term></th></tr>
    </thead>
    <tbody>
      <tr class="ref"><td><b>CDI</b></td><td class="small">Referência da renda fixa</td><td></td><td class="r num">{pct(etfs.cdi.return_12m)}</td><td class="r num">{pct(etfs.cdi.return_36m)}</td><td></td><td class="r num">~0%</td><td class="r num">0%</td></tr>
      {#each etfs.etfs as e}
        <tr>
          <td><b>{e.ticker}</b><div class="tiny">{e.group}</div></td>
          <td class="small">{e.index} — {e.description}{e.pays_income ? " (distribui rendimentos: o preço não inclui)" : ""}</td>
          <td class="r num">{brl(e.last_price)}</td>
          <td class="r num" class:pos={(e.return_12m ?? 0) > etfs.cdi.return_12m} class:neg={(e.return_12m ?? 0) < 0}>{pct(e.return_12m, 1, true)}</td>
          <td class="r num" class:pos={(e.return_36m ?? 0) > etfs.cdi.return_36m} class:neg={(e.return_36m ?? 0) < 0}>{pct(e.return_36m, 1, true)}</td>
          <td class="r num">{e.months_beat_cdi}/{e.months_compared}</td>
          <td class="r num">{pct(e.volatility, 1)}</td>
          <td class="r num neg">{pct(e.max_drawdown, 1)}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>
<p class="tiny">
  Cotações de fechamento da B3 até {dateBR(etfs.end_date)}. Verde: rendeu mais que o CDI no período. Valores passados não garantem resultados futuros.
  Total de {num(etfs.etfs.length)} ETFs acompanhados.
</p>

<div class="callout warn">
  <strong>Repare na coluna “Queda máxima”.</strong> Mesmo ETFs que terminaram o período no positivo chegaram a cair 20% ou mais no caminho.
  Se você precisasse do dinheiro naquele momento, teria realizado o prejuízo. É por isso que bolsa é para prazos longos.
</div>

<Disclaimer />

<style>
  .mt { margin-top: 16px; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
  .chip { display: inline-flex; gap: 6px; align-items: center; border: 1px solid var(--border); background: var(--surface-2); border-radius: 999px; padding: 5px 12px; cursor: pointer; font-size: 0.85rem; }
  .chip.on { border-color: var(--accent); background: var(--accent-soft); font-weight: 600; }
  .chip:disabled { opacity: 0.45; cursor: not-allowed; }
  .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; }
  .flush { padding: 4px 8px; }
  .ref td { background: var(--surface-2); }
  .callout { margin-top: 16px; }
  .grid h3 { margin-bottom: 6px; }
  .grid .card + .card { margin-top: 0; }
</style>
