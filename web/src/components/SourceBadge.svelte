<script lang="ts">
  // The ⓘ badge next to every number: where it came from and when.
  import type { Source } from "../data/types";
  import { dateBR, dateTimeBR } from "../lib/format";
  import { placeBelow } from "../lib/position";

  let { source, label = "" }: { source: Source | undefined | null; label?: string } = $props();
  let open = $state(false);
  let root: HTMLSpanElement | undefined = $state();
  let pos = $state({ left: 0, top: 0, above: false });
  function toggle(e: MouseEvent) {
    open = !open;
    if (open) pos = placeBelow(e.currentTarget as Element, 300);
  }

  function onDocClick(e: MouseEvent) {
    if (open && root && !root.contains(e.target as Node)) open = false;
  }
</script>

<svelte:document onclick={onDocClick} onkeydown={(e) => e.key === "Escape" && (open = false)} />
<svelte:window onscroll={() => (open = false)} onresize={() => (open = false)} />

{#if source}
  <span class="wrap" bind:this={root}>
    <button
      class="badge"
      type="button"
      aria-expanded={open}
      aria-label={`Fonte${label ? " de " + label : ""}: ${source.name}`}
      title="De onde vem esse número?"
      onclick={toggle}>ⓘ</button
    >
    {#if open}
      <span class="pop" class:above={pos.above} role="dialog" style:left={`${pos.left}px`} style:top={`${pos.top}px`}>
        <strong>Fonte</strong>
        <span class="name">{source.name}</span>
        {#if source.reference_date}<span class="meta">Dado de referência: {dateBR(source.reference_date)}</span>{/if}
        {#if source.fetched_at}<span class="meta">Coletado em: {dateTimeBR(source.fetched_at)}</span>{/if}
        {#if source.note}<span class="meta">{source.note}</span>{/if}
        <a href={source.url} target="_blank" rel="noopener noreferrer">Abrir a fonte ↗</a>
      </span>
    {/if}
  </span>
{/if}

<style>
  .wrap { position: relative; display: inline-block; vertical-align: middle; }
  .badge {
    border: 0; background: transparent; color: var(--text-3); cursor: pointer;
    font-size: 0.85em; line-height: 1; padding: 2px 3px; border-radius: 50%;
  }
  .badge:hover, .badge[aria-expanded="true"] { color: var(--accent); }
  .pop {
    position: fixed; z-index: 60;
    width: min(300px, calc(100vw - 16px)); display: flex; flex-direction: column; gap: 4px;
    background: var(--surface); color: var(--text); border: 1px solid var(--border);
    border-radius: 12px; box-shadow: 0 8px 28px rgb(0 0 0 / 18%); padding: 12px 14px;
    font-size: 0.82rem; font-weight: 400; text-align: left; letter-spacing: 0; text-transform: none; white-space: normal;
  }
  .pop.above { transform: translateY(-100%); }
  .pop strong { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-3); }
  .name { font-weight: 600; line-height: 1.35; }
  .meta { color: var(--text-2); }
</style>
