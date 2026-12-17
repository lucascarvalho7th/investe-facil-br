<script lang="ts">
  import { funds } from "../data";
  import type { Fund } from "../data/types";
  import { brl, brlCompact, dateBR, liquidityLabel, monthLabel, num, pct } from "../lib/format";
  import { FUND_RISK_RULE, fundRisk, RISK_ORDER, type Risk } from "../lib/products";
  import Disclaimer from "../components/Disclaimer.svelte";
  import LineChart from "../components/LineChart.svelte";
  import SourceBadge from "../components/SourceBadge.svelte";
  import Term from "../components/Term.svelte";

  const CATS = ["Todas", "Renda Fixa", "Multimercado", "Ações", "Cambial"] as const;
  const SORTS = {
    beat: { label: "Mais meses acima do CDI", fn: (f: Fund) => f.months_beat_cdi + (f.pct_cdi_36m ?? 0) / 100 },
    cdi36: { label: "Maior % do CDI em 36 meses", fn: (f: Fund) => f.pct_cdi_36m ?? -9 },
    r12: { label: "Maior retorno em 12 meses", fn: (f: Fund) => f.return_12m ?? -9 },
    vol: { label: "Menor volatilidade", fn: (f: Fund) => -(f.volatility ?? 9) },
    size: { label: "Maior patrimônio", fn: (f: Fund) => f.net_assets },
  } as const;

  let cat: (typeof CATS)[number] = $state("Renda Fixa");
  let risk: Risk = $state("alto");
  let maxDays = $state(Infinity);
  let maxFee = $state(99);
  let maxMin = $state(1e12);
  let q = $state("");
  let sort: keyof typeof SORTS = $state("beat");
  let page = $state(0);
  let open: string | null = $state(null);
  const PER = 25;
  /** lower-case without accents, so "itau" finds "ITAÚ" */
  const fold = (t: string) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

  const filtered = $derived.by(() => {
    const s = fold(q.trim());
    return funds.funds
      .filter(
        (f) =>
          (cat === "Todas" || f.category === cat) &&
          RISK_ORDER.indexOf(fundRisk(f)) <= RISK_ORDER.indexOf(risk) &&
          f.redemption_days <= maxDays &&
          (maxFee >= 99 || (f.admin_fee != null && f.admin_fee <= maxFee)) &&
          (maxMin >= 1e12 || (f.min_investment != null && f.min_investment <= maxMin)) &&
          (!s || fold(`${f.name} ${f.legal_name} ${f.manager ?? ""}`).includes(s) || f.cnpj.replace(/\D/g, "").includes(s.replace(/\D/g, "") || "#")),
      )
      .sort((a, b) => SORTS[sort].fn(b) - SORTS[sort].fn(a));
  });
  const pages = $derived(Math.max(1, Math.ceil(filtered.length / PER)));
  const rows = $derived(filtered.slice(page * PER, page * PER + PER));
  $effect(() => {
    // back to first page when filters change
    void [cat, risk, maxDays, maxFee, maxMin, q, sort];
    page = 0;
  });

  const cdiMonthly = new Map(funds.cdi.monthly);
  function cumulative(f: Fund) {
    const months = f.monthly.map(([m]) => m);
    let a = 1, b = 1;
    const fund: number[] = [0], cdi: number[] = [0];
    for (const [m, r] of f.monthly) {
      a *= 1 + r;
      b *= 1 + (cdiMonthly.get(m) ?? 0);
      fund.push(a - 1);
      cdi.push(b - 1);
    }
    const first = months[0];
    return { labels: ["início", ...months.map(monthLabel)], fund, cdi, first };
  }
  const riskPill = (r: Risk) => (r === "baixo" ? "good" : r === "médio" ? "warn" : "bad");
  const beatClass = (f: Fund) => (f.months_beat_cdi / Math.max(1, f.months_compared) >= 0.6 ? "pos" : f.months_beat_cdi / Math.max(1, f.months_compared) < 0.4 ? "neg" : "");
</script>

<div class="page-head">
  <h1>Ranking de fundos de investimento <SourceBadge source={funds.sources[0]} label="fundos" /></h1>
  <p>
    {num(funds.funds.length)} <Term id="fundo">fundos</Term> abertos ao público geral, com pelo menos {brlCompact(funds.filters.min_net_assets)} de
    <Term id="pl">patrimônio</Term>, {num(funds.filters.min_shareholders)} cotistas e {funds.filters.months} meses de histórico (dados da CVM até
    {dateBR(funds.end_date)}). No mesmo período, o <Term id="cdi">CDI</Term> rendeu {pct(funds.cdi.return_36m)} em 36 meses e
    {pct(funds.cdi.return_12m)} em 12 meses.
  </p>
</div>

<div class="card filters">
  <div class="field">
    <span class="label">Categoria</span>
    <div class="seg">{#each CATS as c}<button class:on={cat === c} onclick={() => (cat = c)}>{c}</button>{/each}</div>
  </div>
  <div class="field">
    <span class="label">Risco até <Term id="volatilidade">(pela volatilidade)</Term></span>
    <div class="seg">{#each RISK_ORDER as r}<button class:on={risk === r} onclick={() => (risk = r)}>{r}</button>{/each}</div>
  </div>
  <div class="field">
    <label for="liq">Dinheiro na conta em até (<Term id="d-mais">D+</Term>)</label>
    <select id="liq" class="input" bind:value={maxDays}>
      <option value={Infinity}>Qualquer prazo</option><option value={1}>D+1</option><option value={5}>D+5</option><option value={30}>D+30</option>
    </select>
  </div>
  <div class="field">
    <label for="fee"><Term id="taxa-adm">Taxa de administração</Term> até</label>
    <select id="fee" class="input" bind:value={maxFee}>
      <option value={99}>Qualquer</option><option value={0.3}>0,3% a.a.</option><option value={0.5}>0,5% a.a.</option><option value={1}>1% a.a.</option><option value={2}>2% a.a.</option>
    </select>
  </div>
  <div class="field">
    <label for="min">Aplicação mínima até</label>
    <select id="min" class="input" bind:value={maxMin}>
      <option value={1e12}>Qualquer</option><option value={100}>R$ 100</option><option value={1000}>R$ 1.000</option><option value={10000}>R$ 10.000</option>
    </select>
  </div>
  <div class="field">
    <label for="q">Buscar nome, gestor ou CNPJ</label>
    <input id="q" class="input" type="search" placeholder="ex.: DI, Itaú, 12.345.678" bind:value={q} />
  </div>
</div>

<div class="row bar">
  <span class="small muted">{num(filtered.length)} fundos</span>
  <span class="spacer"></span>
  <label class="small" for="sort">Ordenar por</label>
  <select id="sort" class="input" bind:value={sort}>
    {#each Object.entries(SORTS) as [k, s]}<option value={k}>{s.label}</option>{/each}
  </select>
</div>

<div class="table-wrap card flush">
  <table class="data">
    <thead>
      <tr>
        <th>#</th><th>Fundo</th><th class="r">Bateu o CDI</th><th class="r">% do CDI 36m</th><th class="r">12 meses</th>
        <th class="r"><Term id="volatilidade">Volat.</Term></th><th>Risco</th><th class="r">Resgate</th><th class="r">Taxa adm.</th><th class="r">PL</th>
      </tr>
    </thead>
    <tbody>
      {#each rows as f, i (f.cnpj)}
        {@const r = fundRisk(f)}
        <tr class="clickable" class:sel={open === f.cnpj} onclick={() => (open = open === f.cnpj ? null : f.cnpj)}>
          <td class="muted num">{page * PER + i + 1}</td>
          <td class="name"><strong>{f.name}</strong><div class="tiny">{f.category} · {f.anbima_class ?? "—"} · {f.cnpj}</div></td>
          <td class="r num {beatClass(f)}"><b>{f.months_beat_cdi}</b>/{f.months_compared} meses</td>
          <td class="r num">{pct(f.pct_cdi_36m, 0)}</td>
          <td class="r num">{pct(f.return_12m, 1)}</td>
          <td class="r num">{pct(f.volatility, 1)}</td>
          <td><span class="pill {riskPill(r)}">{r}</span></td>
          <td class="r num">D+{f.redemption_days}</td>
          <td class="r num">{f.admin_fee != null ? pct(f.admin_fee / 100, 2) : "—"}</td>
          <td class="r num">{brlCompact(f.net_assets)}</td>
        </tr>
        {#if open === f.cnpj}
          {@const c = cumulative(f)}
          <tr class="detail">
            <td colspan="10">
              <div class="detail-grid">
                <div>
                  <LineChart
                    title="Rentabilidade acumulada: fundo × CDI"
                    labels={c.labels}
                    series={[
                      { name: "Fundo", color: "var(--series-1)", values: c.fund },
                      { name: "CDI", color: "var(--series-2)", values: c.cdi, dashed: true },
                    ]}
                    yFormat={(v) => pct(v, 0)}
                    height={220}
                  />
                </div>
                <dl class="facts">
                  <dt>Rentabilidade 36 meses</dt><dd class="num">{pct(f.return_36m)} ({pct(f.return_36m_annual)} ao ano)</dd>
                  <dt>24 meses / 12 meses</dt><dd class="num">{pct(f.return_24m)} / {pct(f.return_12m)}</dd>
                  <dt>% do CDI (12m / 36m)</dt><dd class="num">{pct(f.pct_cdi_12m, 0)} / {pct(f.pct_cdi_36m, 0)}</dd>
                  <dt><Term id="drawdown">Queda máxima</Term></dt><dd class="num">{pct(f.max_drawdown)}</dd>
                  <dt>Prazo de resgate</dt><dd>{liquidityLabel(f.redemption_days)}{f.grace_days ? ` · carência de ${f.grace_days} dias` : ""}</dd>
                  <dt>Aplicação mínima</dt><dd class="num">{f.min_investment != null ? brl(f.min_investment) : "—"}</dd>
                  <dt>Taxas</dt><dd>{f.admin_fee != null ? `${pct(f.admin_fee / 100, 2)} a.a.` : "não informada"}{f.perf_fee ? " + taxa de performance" : ""}</dd>
                  <dt>Risco informado na lâmina</dt><dd>{f.risk_class ? `${f.risk_class} de 5` : "sem lâmina recente"}</dd>
                  <dt>Cotistas</dt><dd class="num">{num(f.shareholders)}</dd>
                  <dt><Term id="gestor">Gestor</Term></dt><dd>{f.manager ?? "—"}</dd>
                  <dt><Term id="benchmark">Benchmark</Term></dt><dd>{f.benchmark ?? "—"}</dd>
                  <dt>Imposto</dt><dd>{f.category === "Ações" ? "15% sobre o lucro no resgate" : "IR regressivo + come-cotas"}{f.long_term_tax ? " (longo prazo)" : ""}</dd>
                </dl>
              </div>
              <p class="tiny">
                Nome legal: {f.legal_name}. Pesquise o CNPJ {f.cnpj} na sua corretora para ver lâmina e regulamento.
                {#if f.website}Site informado na lâmina: {f.website}.{/if}
              </p>
            </td>
          </tr>
        {/if}
      {:else}
        <tr><td colspan="10" class="muted">Nenhum fundo com esses filtros.</td></tr>
      {/each}
    </tbody>
  </table>
</div>

<div class="row pager">
  <button class="btn" disabled={page === 0} onclick={() => (page -= 1)}>← Anterior</button>
  <span class="small muted">Página {page + 1} de {pages}</span>
  <button class="btn" disabled={page >= pages - 1} onclick={() => (page += 1)}>Próxima →</button>
</div>

<div class="card how">
  <h3>Como ler este ranking</h3>
  <ul class="small">
    <li><b>Bateu o CDI:</b> em quantos dos últimos {funds.filters.months - 1} meses completos o fundo rendeu mais que o CDI. Consistência importa mais que um mês excelente.</li>
    <li><b>% do CDI:</b> rentabilidade do fundo dividida pela do CDI no mesmo período (já líquida da taxa de administração, antes do IR).</li>
    <li><b>Risco:</b> calculado pela <Term id="volatilidade">volatilidade</Term> de 36 meses. {FUND_RISK_RULE}. Quando o fundo publica lâmina, mostramos também a nota de 1 a 5 do administrador.</li>
    <li><b>Resgate (D+N):</b> dias até o dinheiro cair na conta depois do pedido.</li>
    <li>Fundos não têm <Term id="fgc">FGC</Term>. Rentabilidade passada não garante rentabilidade futura.</li>
  </ul>
  <p class="tiny">Fontes: {#each funds.sources as s}<span class="src">{s.name}<SourceBadge source={s} /></span>{/each}</p>
</div>

<Disclaimer />

<style>
  .filters { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
  .seg { display: flex; flex-wrap: wrap; gap: 6px; }
  .seg button { border: 1px solid var(--border); background: var(--surface-2); border-radius: 10px; padding: 6px 10px; cursor: pointer; font-size: 0.85rem; text-transform: capitalize; }
  .seg button.on { background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 600; }
  .bar { margin: 14px 0 8px; }
  .flush { padding: 4px 8px; }
  .clickable { cursor: pointer; }
  .clickable:hover td, .sel td { background: var(--surface-2); }
  .name { min-width: 260px; }
  .detail td { background: var(--surface-2); }
  .detail-grid { display: grid; grid-template-columns: 1.3fr 1fr; gap: 20px; }
  .facts { display: grid; grid-template-columns: auto 1fr; gap: 4px 14px; margin: 0; font-size: 0.86rem; }
  .facts dt { color: var(--text-2); }
  .facts dd { margin: 0; font-weight: 600; }
  .pager { justify-content: center; margin: 14px 0; }
  .how { margin-top: 20px; }
  .src { margin-right: 10px; }
  @media (max-width: 900px) { .detail-grid { grid-template-columns: 1fr; } }
</style>
