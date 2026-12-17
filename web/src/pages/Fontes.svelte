<script lang="ts">
  import { banks, etfs, funds, indicators, tesouro } from "../data";
  import type { Source } from "../data/types";
  import { brlCompact, dateBR, dateTimeBR, num } from "../lib/format";
  import { FUND_RISK_RULE } from "../lib/products";
  import { STATIC_SOURCES } from "../lib/staticSources";

  const live: Source[] = [
    indicators.selic.source,
    indicators.cdi.source,
    indicators.ipca_12m.source,
    indicators.poupanca.source,
    ...indicators.history.sources,
    ...(indicators.focus ? [indicators.focus.source] : []),
    tesouro.source,
    ...funds.sources,
    etfs.source,
  ];
  const STATUS: Record<string, [string, string]> = {
    ok: ["coletado", "good"],
    stale: ["última coleta válida", "warn"],
    blocked: ["bloqueado pelo site", "bad"],
    failed: ["falhou", "bad"],
    no_rates: ["sem taxa na página", ""],
  };
</script>

<div class="page-head">
  <h1>Fontes e método</h1>
  <p>
    Todo número do site tem um ⓘ com a origem. Aqui está a lista completa, a data de cada coleta e como os cálculos são feitos.
    Os dados foram gerados em {dateTimeBR(indicators.generated_at)} pelo script <code>update.py</code>, no seu computador.
  </p>
</div>

<div class="card">
  <h2>Dados oficiais (coletados automaticamente)</h2>
  <div class="table-wrap">
    <table class="data">
      <thead><tr><th>Fonte</th><th>Dado de</th><th>Coletado em</th><th></th></tr></thead>
      <tbody>
        {#each live as s}
          <tr>
            <td>{s.name}{#if s.note}<div class="tiny">{s.note}</div>{/if}</td>
            <td class="num">{dateBR(s.reference_date)}</td>
            <td class="num">{dateTimeBR(s.fetched_at)}</td>
            <td><a href={s.url} target="_blank" rel="noopener noreferrer">abrir ↗</a></td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
</div>

<div class="card">
  <h2>Taxas de bancos (raspagem de páginas públicas)</h2>
  <p class="small muted">
    O script se identifica como <code>investe-facil-br</code>, respeita o <code>robots.txt</code>, faz uma requisição por página com pausa entre
    bancos e não tenta contornar bloqueios. Se a coleta falhar, mostramos a última coleta válida com a data dela.
  </p>
  <div class="table-wrap">
    <table class="data">
      <thead><tr><th>Banco</th><th>Situação</th><th>Ofertas</th><th>Dados de</th><th>Última tentativa</th><th>Página</th></tr></thead>
      <tbody>
        {#each banks.banks as b}
          <tr>
            <td><b>{b.bank}</b> <span class="tiny">({b.kind})</span></td>
            <td><span class="pill {STATUS[b.status]?.[1] ?? ''}">{STATUS[b.status]?.[0] ?? b.status}</span>{#if b.reason}<div class="tiny">{b.reason}</div>{/if}</td>
            <td class="num">{b.offers.length}</td>
            <td class="num">{dateTimeBR(b.scraped_at)}</td>
            <td class="num">{dateTimeBR(b.checked_at)}</td>
            <td><a href={b.url} target="_blank" rel="noopener noreferrer">abrir ↗</a></td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
</div>

<div class="card">
  <h2>Regras e números fixos</h2>
  <ul>
    {#each Object.values(STATIC_SOURCES) as s}
      <li><a href={s.url} target="_blank" rel="noopener noreferrer">{s.name}</a> <span class="tiny">(conferido em {dateBR(s.checked)})</span></li>
    {/each}
  </ul>
</div>

<div class="card" id="metodo">
  <h2>Como calculamos</h2>
  <h3>Ranking de fundos</h3>
  <ul class="small">
    <li>Universo: classes de fundos (FIF) em funcionamento normal, <b>abertas</b>, <b>não exclusivas</b>, para <b>público geral</b>, das categorias Renda Fixa, Multimercado, Ações e Cambial; fundos de previdência ficam de fora (só são acessados via planos PGBL/VGBL).</li>
    <li>Filtros: patrimônio mínimo de {brlCompact(funds.filters.min_net_assets)}, pelo menos {num(funds.filters.min_shareholders)} cotistas e {funds.filters.months} meses de cotas. Fundos com saltos diários acima de 30% na cota (erro de dado) são descartados.</li>
    <li>Rentabilidade: variação da cota (já líquida da taxa de administração, antes do IR). % do CDI = rentabilidade ÷ CDI acumulado no mesmo período.</li>
    <li>Bateu o CDI: meses completos em que a cota rendeu mais que o CDI do mês (o mês corrente, incompleto, fica de fora).</li>
    <li>Volatilidade: desvio-padrão dos retornos diários (log) × √252. Queda máxima: maior queda de um pico até o vale seguinte.</li>
    <li>Risco: {FUND_RISK_RULE}. É uma simplificação didática; a nota de 1 a 5 da lâmina é mostrada quando existe.</li>
    <li>Taxas, aplicação mínima e prazo de resgate vêm da lâmina mais recente (últimos 13 meses) ou, na falta dela, do extrato de informações da CVM.</li>
  </ul>
  <h3>Simulador</h3>
  <ul class="small">
    <li>Juros compostos mensais com taxa anual constante. “X% do CDI” aplica X% sobre a taxa diária do CDI.</li>
    <li>IR pela tabela regressiva aplicado a cada aporte separadamente, conforme o tempo aplicado. Poupança e LCI/LCA são isentas.</li>
    <li>Tesouro: custódia da B3 de 0,20% ao ano (Tesouro Selic isento até R$ 10 mil); supõe levar o título até o vencimento.</li>
    <li>IOF (resgates em menos de 30 dias) não é considerado. Valores “de hoje” descontam a inflação informada.</li>
  </ul>
  <h3>Bolsa</h3>
  <ul class="small">
    <li>Preço de fechamento diário dos ETFs nos arquivos COTAHIST da B3, ajustado para desdobramentos. Não inclui proventos distribuídos.</li>
  </ul>
</div>

<div class="card">
  <h2>Como atualizar os dados</h2>
  <p class="small">Na raiz do repositório:</p>
  <pre><code>python update.py
cd web &amp;&amp; npm run build</code></pre>
  <p class="small muted">O primeiro download leva alguns minutos (cerca de 1 GB de arquivos da CVM e da B3, guardados em <code>.cache/</code>). Depois, só o que mudou é baixado de novo. Abra <code>web/dist/index.html</code> com dois cliques.</p>
</div>

<style>
  .card h2 { font-size: 1.15rem; }
  ul { padding-left: 20px; }
  li { margin-bottom: 4px; }
  pre { background: var(--surface-2); padding: 12px 14px; border-radius: 10px; overflow-x: auto; }
  code { font-family: var(--mono); font-size: 0.88em; }
</style>
