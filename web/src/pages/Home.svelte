<script lang="ts">
  import { banks, funds, indicators, tesouro } from "../data";
  import { dateBR, monthLabel, pct, pctRaw } from "../lib/format";
  import { monthlyToAnnual } from "../lib/finance";
  import { STEPS } from "../lib/journey";
  import { journey } from "../lib/state.svelte";
  import Disclaimer from "../components/Disclaimer.svelte";
  import LineChart from "../components/LineChart.svelte";
  import SourceBadge from "../components/SourceBadge.svelte";
  import StatTile from "../components/StatTile.svelte";
  import Term from "../components/Term.svelte";

  const h = indicators.history;
  const last = 36;
  const months = h.months.slice(-last);
  // 12-month accumulated CDI and IPCA, month by month: easier to read than noisy monthly values.
  function rolling12(values: (number | null)[]): (number | null)[] {
    return values.map((_, i) => {
      if (i < 11) return null;
      let acc = 1;
      for (let k = i - 11; k <= i; k++) {
        const v = values[k];
        if (v == null) return null;
        acc *= 1 + v;
      }
      return acc - 1;
    });
  }
  const cdi12 = rolling12(h.cdi).slice(-last);
  const ipca12 = rolling12(h.ipca).slice(-last);

  const done = $derived(STEPS.filter((s) => (journey.value[s.id]?.length ?? 0) >= s.checklist.length).length);
  const next = $derived(STEPS.find((s) => (journey.value[s.id]?.length ?? 0) < s.checklist.length));
  const poupAnual = monthlyToAnnual(indicators.poupanca.value / 100);
  const real = (1 + indicators.cdi.value / 100) / (1 + indicators.ipca_12m.value / 100) - 1;
  const banksOk = banks.banks.filter((b) => b.status === "ok" || b.status === "stale").length;
</script>

<section class="hero card">
  <div>
    <h1>Comece a investir entendendo o que está fazendo</h1>
    <p>
      Um guia passo a passo para quem nunca investiu: o que significam as siglas, quanto rende cada opção hoje,
      quanto tempo o dinheiro fica preso e qual o risco — com a fonte de cada número (clique no ⓘ).
    </p>
    <div class="row">
      <a class="btn primary" href={next ? "#/jornada" : "#/simulador"}>{next ? `Continuar: ${next.title}` : "Simular meus aportes"}</a>
      <a class="btn" href="#/perfil">Descobrir meu perfil</a>
    </div>
  </div>
  <div class="progress">
    <div class="ring" style:--p={done / STEPS.length}>
      <span class="num">{done}/{STEPS.length}</span>
    </div>
    <span class="small muted">passos concluídos</span>
  </div>
</section>

<h2 class="section">Os números de hoje</h2>
<div class="grid grid-4">
  <StatTile label="Selic" term="selic" value={pctRaw(indicators.selic.value)} sub="ao ano · meta do Copom" source={indicators.selic.source} />
  <StatTile label="CDI" term="cdi" value={pctRaw(indicators.cdi.value)} sub="ao ano · a régua da renda fixa" source={indicators.cdi.source} />
  <StatTile label="Inflação (IPCA)" term="ipca" value={pctRaw(indicators.ipca_12m.value)} sub={`em 12 meses até ${monthLabel(indicators.ipca_12m.date.slice(0, 7))}`} source={indicators.ipca_12m.source} />
  <StatTile label="Poupança" term="poupanca" value={pct(poupAnual, 2)} sub={`ao ano (${pctRaw(indicators.poupanca.value, 4)} ao mês)`} source={indicators.poupanca.source} />
</div>

<div class="grid grid-2 mt">
  <div class="card">
    <h3>A renda fixa está ganhando da inflação?</h3>
    <p class="small muted">
      CDI e IPCA acumulados em 12 meses, mês a mês. Quando a linha do <Term id="cdi">CDI</Term> está acima da do
      <Term id="ipca">IPCA</Term>, quem aplicou a 100% do CDI teve <Term id="rentabilidade-real">ganho real</Term>.
      Hoje: CDI de {pctRaw(indicators.cdi.value)} contra inflação de {pctRaw(indicators.ipca_12m.value)} ≈ <strong>{pct(real, 1)} acima da inflação</strong> (antes do IR).
      <SourceBadge source={h.sources[0]} label="CDI" />
      <SourceBadge source={h.sources[1]} label="IPCA" />
    </p>
    <LineChart
      labels={months.map(monthLabel)}
      series={[
        { name: "CDI (12 meses)", color: "var(--series-1)", values: cdi12 },
        { name: "IPCA (12 meses)", color: "var(--series-2)", values: ipca12 },
      ]}
      yFormat={(v) => pct(v, 0)}
      height={240}
    />
  </div>

  <div class="card">
    <h3>O que o mercado espera <SourceBadge source={indicators.focus?.source} label="Focus" /></h3>
    {#if indicators.focus}
      <p class="small muted">
        Mediana das projeções de economistas no <strong>Boletim Focus</strong> do Banco Central ({dateBR(indicators.focus.survey_date)}).
        Projeções erram — use como referência, não como promessa.
      </p>
      <table class="data">
        <thead><tr><th>Ano</th><th class="r">Inflação (IPCA)</th><th class="r">Selic no fim do ano</th></tr></thead>
        <tbody>
          {#each indicators.focus.ipca as row}
            <tr>
              <td>{row.year}</td>
              <td class="r num">{pctRaw(row.median)}</td>
              <td class="r num">{pctRaw(indicators.focus.selic.find((s) => s.year === row.year)?.median ?? null)}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    {:else}
      <p class="muted">Projeções indisponíveis nesta coleta.</p>
    {/if}
  </div>
</div>

<h2 class="section">O que tem neste guia</h2>
<div class="grid grid-4">
  <a class="card link" href="#/jornada"><strong>🧭 Passo a passo</strong><span>8 etapas, das dívidas à bolsa, com checklist.</span></a>
  <a class="card link" href="#/simulador"><strong>📈 Simulador</strong><span>Aporte mensal: poupança × CDB × LCI × Tesouro, já com IR e inflação.</span></a>
  <a class="card link" href="#/comparar"><strong>⚖️ Comparar e filtrar</strong><span>Filtre por liquidez, risco, garantia e IR. Taxas de {banksOk} bancos.</span></a>
  <a class="card link" href="#/fundos"><strong>🏦 Ranking de fundos</strong><span>{funds.funds.length} fundos abertos ao público, 36 meses de dados da CVM.</span></a>
  <a class="card link" href="#/bolsa"><strong>📊 Bolsa e ETFs</strong><span>Ibovespa, S&amp;P 500, FIIs e ouro, comparados ao CDI.</span></a>
  <a class="card link" href="#/glossario"><strong>📖 Glossário</strong><span>Todas as siglas explicadas sem “economês”.</span></a>
  <a class="card link" href="#/comparar"><strong>🏛️ Tesouro Direto</strong><span>{tesouro.bonds.length} títulos à venda em {dateBR(tesouro.base_date)}.</span></a>
  <a class="card link" href="#/fontes"><strong>🔎 Fontes</strong><span>De onde vem cada número e como calculamos.</span></a>
</div>

<Disclaimer />

<style>
  .hero { display: flex; gap: 24px; align-items: center; justify-content: space-between; background: linear-gradient(135deg, var(--brand), var(--brand-2)); color: #fff; border: 0; padding: 28px; }
  .hero p { color: #d6def0; max-width: 680px; }
  .hero .btn:not(.primary) { background: transparent; color: #fff; border-color: rgb(255 255 255 / 35%); }
  .progress { display: flex; flex-direction: column; align-items: center; gap: 6px; }
  .progress .small { color: #c4cee4; }
  .ring {
    width: 96px; height: 96px; border-radius: 50%; display: grid; place-items: center;
    background: conic-gradient(#00b894 calc(var(--p) * 360deg), rgb(255 255 255 / 15%) 0);
  }
  .ring span { width: 76px; height: 76px; border-radius: 50%; display: grid; place-items: center; background: var(--brand); font-weight: 750; font-size: 1.2rem; }
  .section { margin: 28px 0 12px; }
  .mt { margin-top: 16px; }
  .link { display: flex; flex-direction: column; gap: 4px; color: var(--text); text-decoration: none; padding: 16px; }
  .link:hover { border-color: var(--accent); text-decoration: none; }
  .link span { color: var(--text-2); font-size: 0.88rem; }
  @media (max-width: 700px) { .hero { flex-direction: column; align-items: flex-start; } }
</style>
