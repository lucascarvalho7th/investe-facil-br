<script lang="ts">
  import { GLOSSARY, termById } from "../lib/glossary";
  import { route } from "../lib/router.svelte";
  import { STATIC_SOURCES } from "../lib/staticSources";
  import SourceBadge from "../components/SourceBadge.svelte";

  let q = $state("");
  const focus = $derived(route.query.get("t"));
  const list = $derived.by(() => {
    const fold = (x: string) => x.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    const s = fold(q.trim());
    return GLOSSARY.filter((t) => !s || fold(`${t.term} ${t.full ?? ""} ${t.short}`).includes(s)).sort((a, b) => a.term.localeCompare(b.term, "pt-BR"));
  });

  $effect(() => {
    if (focus) document.getElementById(`g-${focus}`)?.scrollIntoView({ block: "center" });
  });
</script>

<div class="page-head">
  <h1>Glossário</h1>
  <p>Todas as siglas e palavras do mercado financeiro usadas neste guia, explicadas sem “economês”.</p>
</div>

<input class="input search" type="search" placeholder="Buscar: CDI, liquidez, FGC…" bind:value={q} aria-label="Buscar no glossário" />

<div class="list">
  {#each list as t (t.id)}
    <article class="card item" id={`g-${t.id}`} class:hl={focus === t.id}>
      <h3>{t.term}{#if t.full}<span class="full"> — {t.full}</span>{/if}</h3>
      <p>{t.short}</p>
      {#if t.long}<p class="muted small">{t.long}</p>{/if}
      <div class="row small">
        {#if t.see?.length}
          <span class="muted">Veja também:</span>
          {#each t.see as s}<a href={`#/glossario?t=${s}`}>{termById.get(s)?.term ?? s}</a>{/each}
        {/if}
        {#if t.source}<span class="spacer"></span><span class="tiny">Fonte <SourceBadge source={STATIC_SOURCES[t.source]} /></span>{/if}
      </div>
    </article>
  {:else}
    <p class="muted">Nenhum termo encontrado.</p>
  {/each}
</div>

<style>
  .search { width: 100%; max-width: 480px; margin-bottom: 16px; }
  .list { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 14px; }
  .item { margin: 0 !important; }
  .item h3 { margin-bottom: 6px; }
  .full { font-weight: 500; color: var(--text-2); font-size: 0.9rem; }
  .hl { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
</style>
