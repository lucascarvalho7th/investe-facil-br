<script lang="ts">
  import { STATIC_SOURCES } from "../lib/staticSources";
  let { compact = false }: { compact?: boolean } = $props();
</script>

{#if compact}
  <p class="disc tiny">
    Conteúdo educativo. Não é recomendação de investimento. Rentabilidade passada não garante rentabilidade futura.
  </p>
{:else}
  <div class="callout warn disc">
    <strong>Conteúdo educativo, não é recomendação.</strong>
    Este projeto mostra dados públicos e explica conceitos; ele não indica o que <em>você</em> deve comprar. No Brasil,
    recomendar investimentos é atividade de profissional credenciado
    (<a href={STATIC_SOURCES["cvm-recomendacao"].url} target="_blank" rel="noopener noreferrer">Resolução CVM 20/2021</a>).
    Rentabilidade passada não garante rentabilidade futura. Confira taxas e condições na instituição antes de investir.
  </div>
{/if}

<style>
  .disc { margin-top: 16px; }
</style>
