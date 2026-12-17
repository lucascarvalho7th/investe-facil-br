<script lang="ts">
  import { STEPS } from "../lib/journey";
  import { STATIC_SOURCES } from "../lib/staticSources";
  import { journey } from "../lib/state.svelte";
  import RichText from "../components/RichText.svelte";
  import SourceBadge from "../components/SourceBadge.svelte";

  let openId = $state(STEPS.find((s) => (journey.value[s.id]?.length ?? 0) < s.checklist.length)?.id ?? STEPS[0].id);

  const isDone = (id: string, n: number) => (journey.value[id]?.length ?? 0) >= n;

  function toggle(stepId: string, i: number) {
    const cur = new Set(journey.value[stepId] ?? []);
    cur.has(i) ? cur.delete(i) : cur.add(i);
    journey.value = { ...journey.value, [stepId]: [...cur].sort() };
  }
</script>

<div class="page-head">
  <h1>Passo a passo para começar a investir</h1>
  <p>
    Siga na ordem: cada etapa prepara a próxima. Marque o checklist conforme avança — o progresso fica salvo
    só neste computador. Palavras sublinhadas têm explicação: passe o mouse ou toque nelas.
  </p>
</div>

<ol class="steps">
  {#each STEPS as step, i}
    {@const done = isDone(step.id, step.checklist.length)}
    <li class="step card" class:done class:open={openId === step.id}>
      <button class="head" aria-expanded={openId === step.id} onclick={() => (openId = openId === step.id ? "" : step.id)}>
        <span class="n" aria-hidden="true">{done ? "✓" : i + 1}</span>
        <span class="t">
          <strong>{step.title}</strong>
          <span class="muted small">{step.summary}</span>
        </span>
        <span class="chev" aria-hidden="true">{openId === step.id ? "▴" : "▾"}</span>
      </button>
      {#if openId === step.id}
        <div class="body">
          {#each step.paragraphs as p}<p><RichText text={p} /></p>{/each}
          {#if step.sources?.length}
            <p class="tiny">
              Fontes:
              {#each step.sources as sid}<span class="src">{STATIC_SOURCES[sid].name}<SourceBadge source={STATIC_SOURCES[sid]} /></span>{/each}
            </p>
          {/if}
          <div class="check">
            <strong class="small">Checklist</strong>
            {#each step.checklist as item, k}
              <label><input type="checkbox" checked={journey.value[step.id]?.includes(k)} onchange={() => toggle(step.id, k)} /> {item}</label>
            {/each}
          </div>
          <div class="row">
            {#each step.links as l}<a class="btn" href={l.href}>{l.label} →</a>{/each}
            {#if i < STEPS.length - 1}
              <span class="spacer"></span>
              <button class="btn primary" onclick={() => (openId = STEPS[i + 1].id)}>Próxima etapa</button>
            {/if}
          </div>
        </div>
      {/if}
    </li>
  {/each}
</ol>

<style>
  .steps { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 12px; }
  .step { padding: 0; overflow: visible; }
  .step + .step { margin-top: 0; }
  .head { width: 100%; display: flex; gap: 14px; align-items: center; padding: 16px 18px; background: none; border: 0; text-align: left; cursor: pointer; }
  .n {
    flex: none; width: 36px; height: 36px; border-radius: 50%; display: grid; place-items: center;
    background: var(--accent-soft); color: var(--accent); font-weight: 750;
  }
  .done .n { background: var(--good-soft); color: var(--good); }
  .t { display: flex; flex-direction: column; flex: 1; }
  .chev { color: var(--text-3); }
  .body { padding: 0 18px 18px 68px; }
  .check { display: flex; flex-direction: column; gap: 6px; background: var(--surface-2); border-radius: 10px; padding: 12px 14px; margin: 12px 0 16px; }
  .check label { display: flex; gap: 8px; align-items: center; cursor: pointer; }
  .src { margin-right: 10px; }
  @media (max-width: 600px) { .body { padding-left: 18px; } }
</style>
