<script lang="ts">
  import type { Snippet } from "svelte";
  import type { Source } from "../data/types";
  import SourceBadge from "./SourceBadge.svelte";
  import Term from "./Term.svelte";

  let {
    label,
    value,
    sub = "",
    term = "",
    source,
    children,
  }: { label: string; value: string; sub?: string; term?: string; source?: Source | null; children?: Snippet } = $props();
</script>

<div class="tile card">
  <div class="label">
    {#if term}<Term id={term}>{label}</Term>{:else}{label}{/if}
    <SourceBadge {source} {label} />
  </div>
  <div class="value num">{value}</div>
  {#if sub}<div class="sub">{sub}</div>{/if}
  {#if children}{@render children()}{/if}
</div>

<style>
  .tile { padding: 16px 18px; }
  .label { font-size: 0.8rem; font-weight: 700; color: var(--text-2); text-transform: uppercase; letter-spacing: 0.04em; }
  .value { font-size: 1.9rem; font-weight: 750; letter-spacing: -0.02em; margin: 4px 0 2px; }
  .sub { font-size: 0.84rem; color: var(--text-2); }
</style>
