<script lang="ts">
  // Small dependency-free SVG line chart: legend, recessive grid, crosshair tooltip and a table view.
  export interface LineSeries {
    name: string;
    color: string; // CSS color or var(--series-n)
    values: (number | null)[];
    dashed?: boolean;
  }

  let {
    series,
    labels,
    yFormat = (v: number) => v.toLocaleString("pt-BR"),
    height = 280,
    title = "",
  }: { series: LineSeries[]; labels: string[]; yFormat?: (v: number) => string; height?: number; title?: string } = $props();

  let width = $state(640);
  let hover: number | null = $state(null);
  const pad = { top: 12, right: 16, bottom: 28, left: 64 };

  function niceTicks(min: number, max: number, count = 4): number[] {
    if (min === max) return [min];
    const span = max - min;
    const step0 = span / count;
    const mag = 10 ** Math.floor(Math.log10(step0));
    const step = [1, 2, 5, 10].map((m) => m * mag).find((s) => span / s <= count + 0.5) ?? mag * 10;
    const start = Math.floor(min / step) * step;
    const out = [];
    for (let v = start; v <= max + step * 0.5; v += step) out.push(+v.toFixed(10));
    return out;
  }

  const all = $derived(series.flatMap((s) => s.values.filter((v): v is number => v != null)));
  const ticks = $derived(niceTicks(Math.min(...all, all.length ? Infinity : 0), Math.max(...all, all.length ? -Infinity : 1)));
  const yMin = $derived(ticks[0]);
  const yMax = $derived(ticks[ticks.length - 1]);
  const plotW = $derived(Math.max(10, width - pad.left - pad.right));
  const plotH = $derived(height - pad.top - pad.bottom);
  const x = (i: number) => pad.left + (labels.length <= 1 ? 0 : (i / (labels.length - 1)) * plotW);
  const y = (v: number) => pad.top + plotH - ((v - yMin) / (yMax - yMin || 1)) * plotH;

  function path(values: (number | null)[]): string {
    let d = "";
    let pen = false;
    values.forEach((v, i) => {
      if (v == null) return void (pen = false);
      d += `${pen ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`;
      pen = true;
    });
    return d;
  }

  const xTicks = $derived.by(() => {
    const n = labels.length;
    const want = Math.max(2, Math.min(7, Math.floor(plotW / 90)));
    const step = Math.max(1, Math.round((n - 1) / (want - 1)));
    const idx = [];
    for (let i = 0; i < n; i += step) idx.push(i);
    if (idx[idx.length - 1] !== n - 1 && n - 1 - idx[idx.length - 1] < step / 2) idx.pop();
    if (idx[idx.length - 1] !== n - 1) idx.push(n - 1);
    return idx;
  });

  function onMove(e: PointerEvent) {
    const rect = (e.currentTarget as SVGElement).getBoundingClientRect();
    const px = e.clientX - rect.left;
    const i = Math.round(((px - pad.left) / plotW) * (labels.length - 1));
    hover = Math.max(0, Math.min(labels.length - 1, i));
  }

  const tipLeft = $derived(hover == null ? 0 : x(hover) > width * 0.6 ? x(hover) - 12 : x(hover) + 12);
  const tipAlignRight = $derived(hover != null && x(hover) > width * 0.6);
</script>

<figure class="chart" bind:clientWidth={width}>
  {#if title}<figcaption class="title">{title}</figcaption>{/if}
  {#if series.length > 1}
    <ul class="legend">
      {#each series as s}
        <li><span class="sw" class:dashed={s.dashed} style:--c={s.color}></span>{s.name}</li>
      {/each}
    </ul>
  {/if}
  <div class="plot" style:height={`${height}px`}>
    <svg {width} {height} role="img" aria-label={title || "Gráfico de linhas"} onpointermove={onMove} onpointerleave={() => (hover = null)}>
      {#each ticks as t}
        <line class="grid" x1={pad.left} x2={width - pad.right} y1={y(t)} y2={y(t)} />
        <text class="axis" x={pad.left - 8} y={y(t)} dy="0.32em" text-anchor="end">{yFormat(t)}</text>
      {/each}
      {#each xTicks as i}
        <text class="axis" x={x(i)} y={height - 8} text-anchor={i === 0 ? "start" : i === labels.length - 1 ? "end" : "middle"}>{labels[i]}</text>
      {/each}
      {#each series as s}
        <path d={path(s.values)} fill="none" stroke={s.color} stroke-width="2" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray={s.dashed ? "5 4" : undefined} />
      {/each}
      {#if hover != null}
        <line class="cross" x1={x(hover)} x2={x(hover)} y1={pad.top} y2={pad.top + plotH} />
        {#each series as s}
          {#if s.values[hover] != null}
            <circle cx={x(hover)} cy={y(s.values[hover]!)} r="4.5" fill={s.color} stroke="var(--surface)" stroke-width="2" />
          {/if}
        {/each}
      {/if}
    </svg>
    {#if hover != null}
      <div class="tip" class:right={tipAlignRight} style:left={`${tipLeft}px`}>
        <div class="tip-h">{labels[hover]}</div>
        {#each series as s}
          <div class="tip-r"><span class="sw" class:dashed={s.dashed} style:--c={s.color}></span><span>{s.name}</span><b class="num">{s.values[hover] != null ? yFormat(s.values[hover]!) : "—"}</b></div>
        {/each}
      </div>
    {/if}
  </div>
  <details class="tableview">
    <summary>Ver como tabela</summary>
    <div class="table-wrap">
      <table class="data">
        <thead><tr><th>Período</th>{#each series as s}<th class="r">{s.name}</th>{/each}</tr></thead>
        <tbody>
          {#each labels as l, i}
            <tr><td>{l}</td>{#each series as s}<td class="r num">{s.values[i] != null ? yFormat(s.values[i]!) : "—"}</td>{/each}</tr>
          {/each}
        </tbody>
      </table>
    </div>
  </details>
</figure>

<style>
  .chart { margin: 0; position: relative; }
  .title { font-weight: 700; margin-bottom: 6px; }
  .legend { list-style: none; display: flex; flex-wrap: wrap; gap: 6px 16px; padding: 0; margin: 0 0 8px; font-size: 0.85rem; color: var(--text-2); }
  .legend li { display: inline-flex; align-items: center; gap: 6px; }
  .sw { display: inline-block; width: 16px; height: 0; border-top: 3px solid var(--c); border-radius: 2px; }
  .sw.dashed { border-top-style: dashed; }
  .plot { position: relative; }
  svg { display: block; touch-action: pan-y; }
  .grid { stroke: var(--grid); stroke-width: 1; }
  .axis { fill: var(--text-3); font-size: 11px; font-variant-numeric: tabular-nums; }
  .cross { stroke: var(--text-3); stroke-width: 1; stroke-dasharray: 3 3; }
  .tip {
    position: absolute; top: 8px; pointer-events: none; z-index: 5; min-width: 180px;
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px; box-shadow: 0 6px 20px rgb(0 0 0 / 15%);
    padding: 8px 10px; font-size: 0.8rem;
  }
  .tip.right { transform: translateX(-100%); }
  .tip-h { font-weight: 700; margin-bottom: 4px; color: var(--text); }
  .tip-r { display: grid; grid-template-columns: 18px 1fr auto; gap: 6px; align-items: center; color: var(--text-2); }
  .tip-r b { color: var(--text); }
  .tableview { margin-top: 8px; font-size: 0.85rem; }
  .tableview summary { cursor: pointer; color: var(--text-2); }
  .tableview .table-wrap { max-height: 260px; overflow: auto; margin-top: 8px; }
</style>
