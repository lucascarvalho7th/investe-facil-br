<script lang="ts">
  import { pct } from "../lib/format";
  import { PROFILE_INFO, QUESTIONS, scoreQuiz } from "../lib/quiz";
  import { quiz } from "../lib/state.svelte";
  import Disclaimer from "../components/Disclaimer.svelte";
  import Term from "../components/Term.svelte";

  const answered = $derived(QUESTIONS.filter((q) => quiz.value[q.id] != null).length);
  const complete = $derived(answered === QUESTIONS.length);
  const result = $derived(complete ? scoreQuiz(quiz.value) : null);
  const info = $derived(result ? PROFILE_INFO[result.profile] : null);

  function answer(qid: string, i: number) {
    quiz.value = { ...quiz.value, [qid]: i };
  }
  const riskClass = (r: string) => (r === "baixo" ? "good" : r === "médio" ? "warn" : "bad");
</script>

<div class="page-head">
  <h1>Descubra seu perfil de investidor</h1>
  <p>
    Sete perguntas rápidas. O resultado mostra <strong>tipos</strong> de investimento que costumam combinar com cada
    <Term id="perfil">perfil</Term> — é um ponto de partida para estudar, não uma recomendação.
  </p>
</div>

<div class="layout">
  <div class="qs">
    {#each QUESTIONS as q, n}
      <fieldset class="card q">
        <legend><span class="qn">{n + 1}</span>{q.text}</legend>
        {#if q.help}<p class="small muted">{q.help}</p>{/if}
        <div class="opts">
          {#each q.options as o, i}
            <label class="opt" class:sel={quiz.value[q.id] === i}>
              <input type="radio" name={q.id} checked={quiz.value[q.id] === i} onchange={() => answer(q.id, i)} />
              {o.label}
            </label>
          {/each}
        </div>
      </fieldset>
    {/each}
  </div>

  <aside class="result card" aria-live="polite">
    {#if !result || !info}
      <h3>Seu resultado</h3>
      <p class="muted">Responda todas as perguntas ({answered}/{QUESTIONS.length}).</p>
      <div class="bar"><span style:width={`${(answered / QUESTIONS.length) * 100}%`}></span></div>
    {:else}
      <span class="small muted">Seu perfil</span>
      <h2 class="profile">{info.title}</h2>
      {#if result.flags.has("dividas")}
        <div class="callout warn small">
          <strong>Antes de tudo: quite as dívidas caras.</strong> Juros de cartão e cheque especial são muito maiores
          que qualquer rendimento. Veja a etapa 1 do <a href="#/jornada">passo a passo</a>.
        </div>
      {/if}
      {#if result.flags.has("sem-reserva")}
        <div class="callout small">
          <strong>Primeiro passo: <Term id="reserva-emergencia">reserva de emergência</Term>.</strong> Enquanto ela não
          estiver completa, o dinheiro deve ir para algo seguro e com liquidez diária.
        </div>
      {/if}
      <p>{info.text}</p>
      <h3>Exemplo de divisão por tipo</h3>
      <p class="tiny">Ilustração educativa depois da reserva pronta — não é recomendação.</p>
      <ul class="mix">
        {#each info.mix as m}
          <li>
            <div class="row"><span>{m.label}</span><span class="spacer"></span><span class="pill {riskClass(m.risk)}">risco {m.risk}</span><b class="num">{pct(m.share, 0)}</b></div>
            <div class="bar"><span style:width={`${m.share * 100}%`}></span></div>
          </li>
        {/each}
      </ul>
      <div class="row">
        <a class="btn primary" href="#/comparar">Ver opções que combinam</a>
        <button class="btn" onclick={() => (quiz.value = {})}>Refazer</button>
      </div>
    {/if}
  </aside>
</div>

<Disclaimer />

<style>
  .layout { display: grid; grid-template-columns: 1fr 360px; gap: 20px; align-items: start; }
  .qs { display: flex; flex-direction: column; gap: 12px; }
  .q { margin: 0; }
  .q + .q { margin-top: 0; }
  legend { font-weight: 650; display: flex; gap: 10px; align-items: baseline; float: left; width: 100%; margin-bottom: 8px; }
  legend + * { clear: both; }
  .qn { flex: none; color: var(--accent); font-weight: 800; }
  .opts { display: flex; flex-wrap: wrap; gap: 8px; clear: both; }
  .opt { border: 1px solid var(--border); border-radius: 10px; padding: 8px 12px; cursor: pointer; display: flex; gap: 8px; align-items: center; background: var(--surface-2); }
  .opt.sel { border-color: var(--accent); background: var(--accent-soft); }
  .result { position: sticky; top: 80px; }
  .profile { font-size: 1.8rem; color: var(--accent); margin: 0 0 10px; }
  .callout { margin-bottom: 10px; }
  .mix { list-style: none; padding: 0; margin: 0 0 16px; display: flex; flex-direction: column; gap: 10px; font-size: 0.9rem; }
  .mix .row { gap: 8px; }
  .bar { height: 8px; border-radius: 4px; background: var(--surface-2); overflow: hidden; margin-top: 4px; }
  .bar span { display: block; height: 100%; background: var(--accent); border-radius: 4px; }
  @media (max-width: 960px) { .layout { grid-template-columns: 1fr; } .result { position: static; } }
</style>
