<script lang="ts">
  import { banks, tesouro } from "../data";
  import type { BankResult, Source } from "../data/types";
  import { brl, dateBR, dateTimeBR, pctRaw } from "../lib/format";
  import { buildProducts, LIQ_LABEL, LIQ_ORDER, RISK_ORDER, type Liquidity, type Risk } from "../lib/products";
  import { scoreQuiz, QUESTIONS } from "../lib/quiz";
  import { STATIC_SOURCES } from "../lib/staticSources";
  import { quiz } from "../lib/state.svelte";
  import Disclaimer from "../components/Disclaimer.svelte";
  import SourceBadge from "../components/SourceBadge.svelte";
  import Term from "../components/Term.svelte";

  const products = buildProducts();
  let liq: Liquidity = $state("vencimento");
  let risk: Risk = $state("alto");
  let guaranteed = $state(false);
  let taxFree = $state(false);

  const profile = $derived(Object.keys(quiz.value).length === QUESTIONS.length ? scoreQuiz(quiz.value).profile : null);
  function applyProfile() {
    if (!profile) return;
    risk = profile === "conservador" ? "baixo" : profile === "moderado" ? "médio" : "alto";
  }

  const shown = $derived(
    products.filter(
      (p) =>
        LIQ_ORDER.indexOf(p.liquidity) <= LIQ_ORDER.indexOf(liq) &&
        RISK_ORDER.indexOf(p.risk) <= RISK_ORDER.indexOf(risk) &&
        (!guaranteed || p.guarantee !== "Nenhuma") &&
        (!taxFree || p.irExempt),
    ),
  );
  const riskPill = (r: Risk) => (r === "baixo" ? "good" : r === "médio" ? "warn" : "bad");

  // bank offers
  const offerRows = $derived(
    banks.banks
      .flatMap((b) => b.offers.map((o) => ({ ...o, bank: b.bank, b })))
      .filter((o) => liq !== "imediata" || o.liquidity.startsWith("diária"))
      .filter((o) => !taxFree || o.ir_exempt)
      .sort((a, b) => b.rate_pct_cdi - a.rate_pct_cdi),
  );
  const notScraped = banks.banks.filter((b) => b.offers.length === 0);
  const bankSource = (b: BankResult): Source => ({
    id: b.bank, name: `${b.bank} — página pública (raspagem automática)`, url: b.url,
    fetched_at: b.scraped_at, note: b.status === "stale" ? "Última coleta válida; a coleta mais recente falhou." : null,
  });
  const STATUS: Record<string, string> = {
    blocked: "o site bloqueia acesso automatizado",
    failed: "falha na coleta",
    no_rates: "a página pública não informa taxas",
    stale: "dado antigo",
  };

  // Tesouro: show the main bonds people buy
  let allBonds = $state(false);
  const simple = (name: string) => !/Juros|Renda\+|Educa\+/.test(name);
  const bondsAll = tesouro.bonds.filter((b) => b.index !== "outro").sort((a, b) => a.index.localeCompare(b.index) || a.maturity.localeCompare(b.maturity));
  const bonds = $derived(allBonds ? bondsAll : bondsAll.filter((b) => simple(b.name)));
  const bondRate = (b: (typeof bonds)[number]) =>
    b.index === "selic" ? `Selic + ${pctRaw(b.buy_rate)}` : b.index === "ipca" ? `IPCA + ${pctRaw(b.buy_rate)}` : `${pctRaw(b.buy_rate)} ao ano`;
  const minInvest = (pu: number) => Math.max(pu * 0.01, 30);
</script>

<div class="page-head">
  <h1>Comparar e filtrar investimentos</h1>
  <p>
    Diga quando pode precisar do dinheiro e quanto risco aceita: a lista mostra só o que combina. Depois, veja as taxas
    que os bancos publicam hoje e os títulos do Tesouro à venda.
  </p>
</div>

<div class="card filters">
  <div class="field">
    <span class="label">Quando você pode precisar do dinheiro? (<Term id="liquidez">liquidez</Term>)</span>
    <div class="seg">
      <button class:on={liq === "imediata"} onclick={() => (liq = "imediata")}>A qualquer momento</button>
      <button class:on={liq === "dias"} onclick={() => (liq = "dias")}>Posso esperar alguns dias</button>
      <button class:on={liq === "vencimento"} onclick={() => (liq = "vencimento")}>Posso deixar preso por anos</button>
    </div>
  </div>
  <div class="field">
    <span class="label">Até quanto <Term id="risco">risco</Term> você aceita?</span>
    <div class="seg">
      {#each RISK_ORDER as r}<button class:on={risk === r} onclick={() => (risk = r)}>{r[0].toUpperCase() + r.slice(1)}</button>{/each}
    </div>
    {#if profile}<button class="linkbtn small" onclick={applyProfile}>Usar meu perfil ({profile})</button>{/if}
  </div>
  <div class="field checks">
    <label><input type="checkbox" bind:checked={guaranteed} /><span>Só com garantia (<Term id="fgc">FGC</Term> ou Tesouro Nacional)</span></label>
    <label><input type="checkbox" bind:checked={taxFree} /><span>Só isentos de <Term id="ir-regressivo">IR</Term></span></label>
  </div>
</div>

<p class="small muted count">{shown.length} de {products.length} tipos de investimento · {LIQ_LABEL[liq]}</p>

<div class="table-wrap card flush">
  <table class="data">
    <thead>
      <tr><th>Investimento</th><th>Rende hoje</th><th>Liquidez</th><th>Risco</th><th>Garantia</th><th>Imposto</th><th>Mínimo</th></tr>
    </thead>
    <tbody>
      {#each shown as p (p.id)}
        <tr>
          <td>
            <strong>{p.name}</strong>
            <div class="small muted">{p.what}</div>
            <div class="terms">{#each p.terms.slice(0, 3) as t}<Term id={t} />{/each}</div>
          </td>
          <td class="small">{p.returnText} <SourceBadge source={p.returnSource} /></td>
          <td class="small">{p.liquidityText}</td>
          <td><span class="pill {riskPill(p.risk)}">{p.risk}</span><div class="tiny">{p.riskText}</div></td>
          <td class="small">{p.guaranteeText}</td>
          <td class="small">{p.taxText}</td>
          <td class="small">{p.minimum}{#if p.page}<div><a href={p.page}>detalhes →</a></div>{/if}</td>
        </tr>
      {:else}
        <tr><td colspan="7" class="muted">Nada combina com todos esses filtros. Tente aceitar um pouco mais de prazo ou risco.</td></tr>
      {/each}
    </tbody>
  </table>
</div>
<p class="tiny">
  Classificação de risco e liquidez simplificada para iniciantes <SourceBadge source={STATIC_SOURCES["projeto-classificacao"]} />.
  Garantia do FGC <SourceBadge source={STATIC_SOURCES["fgc"]} /> · IR <SourceBadge source={STATIC_SOURCES["lei-11033"]} />.
</p>

<h2 class="section">Taxas publicadas pelos bancos</h2>
<p class="small muted">
  Coletadas automaticamente das páginas públicas de cada banco, na data indicada. Ofertas mudam com frequência e podem ter
  regras extras: <strong>confira no app antes de investir</strong>. Todas são cobertas pelo <Term id="fgc">FGC</Term> até R$ 250 mil.
</p>
<div class="table-wrap card flush">
  <table class="data">
    <thead><tr><th>Banco</th><th>Produto</th><th class="r"><Term id="pct-cdi">% do CDI</Term></th><th>Liquidez</th><th class="r">Mínimo</th><th>Condições</th><th>Coletado em</th></tr></thead>
    <tbody>
      {#each offerRows as o}
        <tr>
          <td><strong>{o.bank}</strong> <span class="pill">{o.b.kind}</span></td>
          <td>{o.product}</td>
          <td class="r num"><b>{o.rate_is_max ? "até " : ""}{o.rate_pct_cdi.toLocaleString("pt-BR")}%</b></td>
          <td class="small">{o.liquidity}</td>
          <td class="r num small">{o.min_investment != null ? brl(o.min_investment, false) : "—"}</td>
          <td class="small">{o.conditions ?? "—"}</td>
          <td class="small">{dateTimeBR(o.b.scraped_at)} <SourceBadge source={bankSource(o.b)} />{#if o.b.status === "stale"}<div><span class="pill warn">dado antigo</span></div>{/if}</td>
        </tr>
      {:else}
        <tr><td colspan="7" class="muted">Nenhuma oferta coletada combina com os filtros.</td></tr>
      {/each}
    </tbody>
  </table>
</div>
{#if notScraped.length}
  <div class="card notscraped">
    <strong class="small">Bancos sem taxa coletada</strong>
    <ul>
      {#each notScraped as b}
        <li class="small"><b>{b.bank}</b> ({b.kind}): {STATUS[b.status] ?? b.status} — verificado em {dateTimeBR(b.checked_at)}.
          <a href={b.url} target="_blank" rel="noopener noreferrer">ver página ↗</a></li>
      {/each}
    </ul>
    <p class="tiny">Não contornamos bloqueios: se o banco não permite acesso automatizado, consulte o app e digite a taxa no <a href="#/simulador">simulador</a>.</p>
  </div>
{/if}

<h2 class="section">Tesouro Direto: títulos à venda <SourceBadge source={tesouro.source} label="Tesouro Direto" /></h2>
<p class="small muted">Taxas de compra de {dateBR(tesouro.base_date)}. Para iniciantes, os mais simples são <Term id="tesouro-selic">Selic</Term>, <Term id="tesouro-prefixado">Prefixado</Term> e <Term id="tesouro-ipca">IPCA+</Term> sem juros semestrais.</p>
<div class="table-wrap card flush">
  <table class="data">
    <thead><tr><th>Título</th><th>Vencimento</th><th>Rentabilidade</th><th class="r">Preço de 1 título</th><th class="r">Mínimo aprox.</th><th>Para que serve</th></tr></thead>
    <tbody>
      {#each bonds as b}
        <tr>
          <td><strong>{b.name}</strong></td>
          <td class="num">{dateBR(b.maturity)}</td>
          <td class="num">{bondRate(b)}</td>
          <td class="r num">{brl(b.buy_price)}</td>
          <td class="r num">{brl(minInvest(b.buy_price))}</td>
          <td class="small">{b.description}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>
<div class="row"><button class="btn" onclick={() => (allBonds = !allBonds)}>{allBonds ? "Mostrar só os mais simples" : `Mostrar todos os ${bondsAll.length} títulos (Renda+, Educa+, juros semestrais)`}</button></div>
<p class="tiny">Mínimo: 1% do preço do título, respeitando o valor mínimo de cerca de R$ 30 <SourceBadge source={STATIC_SOURCES["tesouro-direto"]} />.</p>

<Disclaimer />

<style>
  .filters { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 18px; }
  .seg { display: flex; flex-wrap: wrap; gap: 6px; }
  .seg button { border: 1px solid var(--border); background: var(--surface-2); border-radius: 10px; padding: 7px 12px; cursor: pointer; font-size: 0.88rem; }
  .seg button.on { background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 600; }
  .checks { gap: 8px; justify-content: center; }
  .checks label { display: flex; gap: 8px; align-items: center; font-size: 0.9rem; cursor: pointer; }
  .linkbtn { background: none; border: 0; color: var(--accent); cursor: pointer; padding: 4px 0; text-align: left; }
  .count { margin: 14px 0 8px; }
  .flush { padding: 4px 8px; }
  .terms { display: flex; gap: 10px; flex-wrap: wrap; font-size: 0.78rem; margin-top: 4px; color: var(--text-2); }
  .section { margin: 32px 0 6px; }
  .notscraped { margin-top: 12px; }
  .notscraped ul { margin: 6px 0; padding-left: 18px; }
</style>
