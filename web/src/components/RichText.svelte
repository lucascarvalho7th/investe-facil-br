<script lang="ts">
  // Renders text with [[termId|label]] glossary links and **bold**, without using {@html}.
  import Term from "./Term.svelte";

  let { text }: { text: string } = $props();

  type Part = { kind: "text" | "bold" | "term"; value: string; id?: string };
  const parts = $derived.by(() => {
    const out: Part[] = [];
    const re = /\[\[([a-z0-9-]+)\|([^\]]+)\]\]|\*\*([^*]+)\*\*/g;
    let last = 0;
    for (const m of text.matchAll(re)) {
      if (m.index! > last) out.push({ kind: "text", value: text.slice(last, m.index) });
      if (m[1]) out.push({ kind: "term", id: m[1], value: m[2] });
      else out.push({ kind: "bold", value: m[3] });
      last = m.index! + m[0].length;
    }
    if (last < text.length) out.push({ kind: "text", value: text.slice(last) });
    return out;
  });
</script>

{#each parts as p}{#if p.kind === "term"}<Term id={p.id!}>{p.value}</Term>{:else if p.kind === "bold"}<strong>{p.value}</strong>{:else}{p.value}{/if}{/each}
