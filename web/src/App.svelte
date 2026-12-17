<script lang="ts">
  import { indicators } from "./data";
  import { dateBR } from "./lib/format";
  import { ROUTES, route } from "./lib/router.svelte";
  import Disclaimer from "./components/Disclaimer.svelte";
  import Home from "./pages/Home.svelte";
  import Jornada from "./pages/Jornada.svelte";
  import Perfil from "./pages/Perfil.svelte";
  import Simulador from "./pages/Simulador.svelte";
  import Comparar from "./pages/Comparar.svelte";
  import Fundos from "./pages/Fundos.svelte";
  import Bolsa from "./pages/Bolsa.svelte";
  import Glossario from "./pages/Glossario.svelte";
  import Fontes from "./pages/Fontes.svelte";

  const PAGES: Record<string, any> = {
    "/": Home,
    "/jornada": Jornada,
    "/perfil": Perfil,
    "/simulador": Simulador,
    "/comparar": Comparar,
    "/fundos": Fundos,
    "/bolsa": Bolsa,
    "/glossario": Glossario,
    "/fontes": Fontes,
  };
  const Page = $derived(PAGES[route.path] ?? Home);
  let menuOpen = $state(false);
</script>

<div class="shell">
  <header class="topbar">
    <button class="menu-btn" aria-label="Abrir menu" aria-expanded={menuOpen} onclick={() => (menuOpen = !menuOpen)}>☰</button>
    <a class="logo" href="#/">
      <span class="mark">IF</span>
      <span>Investe Fácil <small>BR</small></span>
    </a>
    <span class="spacer"></span>
    <span class="updated">Dados de {dateBR(indicators.generated_at)}</span>
  </header>

  <nav class="side" class:open={menuOpen} aria-label="Navegação principal">
    {#each ROUTES as r}
      <a href={`#${r.path}`} class:active={route.path === r.path} onclick={() => (menuOpen = false)}>
        <span class="ico" aria-hidden="true">{r.icon}</span>{r.label}
      </a>
    {/each}
    <div class="side-foot">
      Projeto open source e educativo.<br />Nada aqui é recomendação de investimento.
    </div>
  </nav>

  <main>
    <Page />
    <footer class="foot">
      <Disclaimer compact />
      <p class="tiny">
        Dados gerados localmente em {dateBR(indicators.generated_at)} a partir de fontes oficiais —
        veja <a href="#/fontes">Fontes e método</a>. Para atualizar, rode <code>python update.py</code> e <code>npm run build</code>.
      </p>
    </footer>
  </main>
</div>

<style>
  .shell {
    display: grid; min-height: 100vh;
    grid-template-columns: 250px 1fr; grid-template-rows: 60px 1fr;
    grid-template-areas: "top top" "side main";
  }
  .topbar {
    grid-area: top; position: sticky; top: 0; z-index: 20;
    display: flex; align-items: center; gap: 12px; padding: 0 20px;
    background: var(--brand); color: var(--brand-ink);
  }
  .logo { display: flex; align-items: center; gap: 10px; color: #fff; font-weight: 750; font-size: 1.08rem; text-decoration: none; }
  .logo small { font-weight: 600; opacity: 0.7; }
  .mark {
    display: grid; place-items: center; width: 34px; height: 34px; border-radius: 10px;
    background: linear-gradient(135deg, #2f80ff, #00b894); font-size: 0.85rem; letter-spacing: 0;
  }
  .updated { font-size: 0.8rem; opacity: 0.8; }
  .menu-btn { display: none; background: transparent; border: 0; color: #fff; font-size: 1.4rem; cursor: pointer; }
  .side {
    grid-area: side; position: sticky; top: 60px; align-self: start; height: calc(100vh - 60px);
    display: flex; flex-direction: column; gap: 2px; padding: 16px 12px; overflow-y: auto;
    background: var(--brand-2); color: #cfd8ea;
  }
  .side a {
    display: flex; align-items: center; gap: 10px; padding: 10px 12px; border-radius: 10px;
    color: #cfd8ea; font-weight: 550; text-decoration: none;
  }
  .side a:hover { background: rgb(255 255 255 / 8%); color: #fff; }
  .side a.active { background: rgb(255 255 255 / 14%); color: #fff; }
  .ico { width: 22px; text-align: center; }
  .side-foot { margin-top: auto; padding: 12px; font-size: 0.75rem; color: #9fb0cf; line-height: 1.4; }
  main { grid-area: main; padding: 28px clamp(16px, 3vw, 40px) 40px; max-width: 1240px; width: 100%; min-width: 0; }
  .foot { margin-top: 40px; border-top: 1px solid var(--border); padding-top: 12px; }
  code { font-family: var(--mono); font-size: 0.9em; background: var(--surface-2); padding: 1px 5px; border-radius: 5px; }

  .shell { background: linear-gradient(to right, var(--brand-2) 250px, transparent 250px); }

  @media (max-width: 860px) {
    .shell { background: none; grid-template-columns: 1fr; grid-template-areas: "top" "main"; }
    .menu-btn { display: block; }
    .updated { display: none; }
    .side { position: fixed; top: 60px; left: 0; width: 270px; z-index: 25; transform: translateX(-100%); transition: transform 0.2s; }
    .side.open { transform: none; box-shadow: 8px 0 30px rgb(0 0 0 / 30%); }
  }
</style>
