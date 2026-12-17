// Hash router: works when the page is opened straight from disk (file://).
export const ROUTES = [
  { path: "/", label: "Início", icon: "🏠" },
  { path: "/jornada", label: "Passo a passo", icon: "🧭" },
  { path: "/perfil", label: "Meu perfil", icon: "🧩" },
  { path: "/simulador", label: "Simulador", icon: "📈" },
  { path: "/comparar", label: "Comparar e filtrar", icon: "⚖️" },
  { path: "/fundos", label: "Ranking de fundos", icon: "🏦" },
  { path: "/bolsa", label: "Bolsa e ETFs", icon: "📊" },
  { path: "/glossario", label: "Glossário", icon: "📖" },
  { path: "/fontes", label: "Fontes e método", icon: "🔎" },
] as const;

function read(): { path: string; query: URLSearchParams } {
  const raw = location.hash.replace(/^#/, "") || "/";
  const [path, q = ""] = raw.split("?");
  return { path, query: new URLSearchParams(q) };
}

export const route = $state(read());

window.addEventListener("hashchange", () => {
  const next = read();
  route.path = next.path;
  route.query = next.query;
  window.scrollTo({ top: 0 });
});

export const go = (href: string) => (location.hash = href.replace(/^#/, ""));
