<script lang="ts">
  // A glossary word: dotted underline, explanation on hover/focus, click opens the glossary.
  import type { Snippet } from "svelte";
  import { termById } from "../lib/glossary";
  import { placeBelow } from "../lib/position";

  let { id, children }: { id: string; children?: Snippet } = $props();
  const t = $derived(termById.get(id));
  let pos: { left: number; top: number; above: boolean } | null = $state(null);
  const show = (e: Event) => (pos = placeBelow(e.currentTarget as Element, 320));
  const hide = () => (pos = null);
</script>

{#if t}<a class="term" href={`#/glossario?t=${id}`} aria-describedby={`tip-${id}`} onmouseenter={show} onmouseleave={hide} onfocus={show} onblur={hide}>{#if children}{@render children()}{:else}{t.term}{/if}<span class="tip" class:open={pos} class:above={pos?.above} role="tooltip" id={`tip-${id}`} style:left={`${pos?.left ?? 0}px`} style:top={`${pos?.top ?? 0}px`}><strong>{t.term}{t.full ? ` — ${t.full}` : ""}</strong>{t.short}</span></a>{:else if children}{@render children()}{/if}

<style>
  .term {
    color: inherit; text-decoration: underline dotted var(--accent);
    text-decoration-thickness: 2px; text-underline-offset: 3px; cursor: help;
  }
  .tip {
    display: none; position: fixed; z-index: 60; width: min(320px, calc(100vw - 16px)); padding: 10px 12px; border-radius: 10px;
    background: var(--brand); color: #fff; font-size: 0.82rem; font-weight: 400; line-height: 1.45;
    box-shadow: 0 8px 24px rgb(0 0 0 / 25%); white-space: normal; text-transform: none; letter-spacing: 0; text-align: left;
    pointer-events: none;
  }
  .tip.above { transform: translateY(-100%); }
  .tip strong { display: block; margin-bottom: 2px; }
  .tip.open { display: block; }
</style>
