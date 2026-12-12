import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, ArrowUpRight, Blocks, CheckCircle2, Compass, GitBranch, Code2, PackageCheck, Search, ShieldCheck, ShoppingBag, Coffee, BookOpen } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api, type Modo } from "../api";
import ConectarIA, { type EleccionIA } from "@/components/ConectarIA";
import "./Inicio.css";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";

const EJEMPLOS = [
  { titulo: "Tienda deportiva", icono: ShoppingBag, texto: "Quiero una tienda en línea para mi negocio de artículos deportivos llamado SportZone." },
  { titulo: "Marca de café", icono: Coffee, texto: "Vendo café de altura y quiero una tienda en línea para mi marca." },
  { titulo: "Papelería", icono: BookOpen, texto: "Tengo una papelería y quiero un catálogo de productos con carrito." },
];

const PASOS = [
  { titulo: "Descubre", texto: "Los agentes entienden tu idea y buscan proyectos de código abierto en GitHub.", icono: Search },
  { titulo: "Evalúa y elige", texto: "Compara licencias, alternativas y limitaciones. Tú decides qué base utilizar.", icono: Compass },
  { titulo: "Adapta", texto: "Personaliza el proyecto elegido con tu marca, textos y necesidades.", icono: Blocks },
  { titulo: "Valida", texto: "Comprueba el resultado con pruebas reales y conoce lo que queda pendiente.", icono: ShieldCheck },
];

export default function Inicio() {
  const [descripcion, setDescripcion] = useState("");
  const [modo, setModo] = useState<Modo>("comercial");
  const [iaElegida, setIaElegida] = useState<EleccionIA>("prueba");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState("");
  const ir = useNavigate();

  useEffect(() => {
    const anterior = document.title;
    document.title = "OpenMeld — Antes de programar, descubre";
    return () => { document.title = anterior; };
  }, []);

  async function empezar(e: FormEvent) {
    e.preventDefault();
    if (enviando || descripcion.trim().length < 10) return;
    setEnviando(true);
    setError("");
    try {
      const conexion = iaElegida === "prueba" ? null : iaElegida;
      const { id } = await api.crear(descripcion.trim(), modo, conexion);
      ir(`/proyecto/${id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No pudimos crear el proyecto. Intenta nuevamente.");
      setEnviando(false);
    }
  }

  function elegirEjemplo(texto: string) {
    setDescripcion(texto);
    setError("");
    document.getElementById("desc")?.focus();
  }

  return (
    <div className="openmeld-home min-h-screen bg-background text-foreground font-sans">
      <SiteHeader/>

      <main>
        <section className="om-hero px-5 pb-10 pt-12 sm:px-8 sm:pb-14 sm:pt-14" aria-labelledby="hero-titulo">
          <div className="mx-auto flex max-w-3xl flex-col items-center text-center">
            <Badge variant="outline" className="gap-1.5 rounded-full bg-background px-3 py-1"><GitBranch className="size-3.5" aria-hidden="true" /> Del código abierto a tu propio producto</Badge>
            <h1 id="hero-titulo" className="mt-5 text-[clamp(2.5rem,5.2vw,4rem)] font-semibold leading-[1.06] tracking-[-0.055em]">Antes de programar,<br />descubre.</h1>
            <p className="mt-4 max-w-xl text-base leading-relaxed text-muted-foreground sm:text-lg">
              Descubre cuánto de tu idea ya existe. Ahorra tiempo, dinero y tokens construyendo sobre software de código abierto.
            </p>
          </div>

          <Card id="empezar" className="mx-auto mt-7 max-w-3xl scroll-mt-5 gap-0 p-4 shadow-sm sm:p-5">
            <form onSubmit={empezar} aria-busy={enviando} className="space-y-4">
              <div>
                <label className="om-label text-base font-medium" htmlFor="desc">¿Qué quieres construir?</label>
                <textarea id="desc" className="om-textarea mt-2 min-h-24 w-full resize-y rounded-xl border border-input bg-background p-3.5 text-sm leading-relaxed text-foreground placeholder:text-muted-foreground" rows={3} value={descripcion} onChange={(e) => setDescripcion(e.target.value)} placeholder="Quiero una tienda en línea para mi negocio de…" disabled={enviando} aria-describedby="om-alcance" />
              </div>
              <fieldset className="min-w-0">
                <legend className="mb-2 text-xs font-medium text-muted-foreground">¿Cómo la vas a usar?</legend>
                <div className="grid grid-cols-2 gap-1 rounded-xl bg-muted p-1">
                  {(["comercial", "personal"] as Modo[]).map((m) => (
                    <label key={m} className={`om-mode relative flex min-h-10 cursor-pointer items-center justify-center gap-2 rounded-lg px-2 py-2 text-center text-sm font-medium transition-colors ${modo === m ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}>
                      <input className="sr-only" type="radio" name="modo" value={m} checked={modo === m} onChange={() => setModo(m)} disabled={enviando} />
                      {modo === m && <CheckCircle2 className="size-4 shrink-0" aria-hidden="true" />}
                      <span>{m === "comercial" ? "Uso comercial" : "Uso personal"}</span>
                    </label>
                  ))}
                </div>
                <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{modo === "comercial" ? "Evaluamos las licencias según los criterios comerciales del proyecto." : "Consideramos más alternativas, mostrando sus condiciones y advertencias."}</p>
              </fieldset>
              <ConectarIA valor={iaElegida} onElegir={setIaElegida} disabled={enviando} />
              {error && <p role="alert" className="rounded-lg border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive">{error}</p>}
              <div className="flex flex-col-reverse gap-3 border-t border-border pt-4 sm:flex-row sm:items-center sm:justify-between">
                <p id="om-alcance" className="text-xs leading-relaxed text-muted-foreground">Disponible en el MVP:<br className="hidden sm:block" /> tiendas en línea para pequeños negocios.</p>
                <Button type="submit" size="lg" className="h-11 w-full gap-2 text-sm sm:w-auto sm:px-5" disabled={descripcion.trim().length < 10 || enviando}>
                  {enviando ? "Iniciando proyecto…" : "Descubrir soluciones"}<ArrowRight aria-hidden="true" />
                </Button>
              </div>
            </form>
          </Card>

          <section aria-label="Ideas para comenzar" className="mx-auto mt-4 flex max-w-3xl flex-wrap items-center justify-center gap-2">
            <span className="mr-1 text-xs text-muted-foreground">Prueba con:</span>
            {EJEMPLOS.map(({ titulo, texto, icono: Icono }) => (
              <Button type="button" variant="outline" size="sm" className="h-8 rounded-full bg-background" key={titulo} disabled={enviando} onClick={() => elegirEjemplo(texto)}>
                <Icono aria-hidden="true" />{titulo}
              </Button>
            ))}
          </section>
        </section>

        <section className="border-y border-border bg-muted/35" aria-label="Principios del producto">
          <div className="mx-auto grid max-w-6xl gap-5 px-5 py-5 sm:grid-cols-3 sm:gap-3 sm:px-8">
            {[{ icono: Code2, texto: "Proyectos reales de GitHub" }, { icono: ShieldCheck, texto: "Licencias y pruebas visibles" }, { icono: PackageCheck, texto: "Tu proyecto, tu siguiente paso" }].map(({ icono: Icono, texto }) => (
              <div key={texto} className="flex items-center justify-center gap-2 text-sm font-medium"><Icono className="size-4 text-muted-foreground" aria-hidden="true" />{texto}</div>
            ))}
          </div>
        </section>

        <div className="mx-auto max-w-6xl px-5 sm:px-8">
          <section id="por-que" className="grid scroll-mt-8 gap-7 py-14 sm:py-20 lg:grid-cols-[1fr_1.1fr] lg:items-center lg:gap-14">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-foreground">Una forma más inteligente de empezar</p>
              <h2 className="mt-3 max-w-lg text-3xl font-semibold tracking-tight sm:text-4xl">No todo lo que imaginas necesita construirse desde cero.</h2>
              <p className="mt-4 max-w-lg text-base leading-relaxed text-muted-foreground">La IA puede ayudarte a programar, pero generar y corregir código sin una ruta clara consume recursos. OpenMeld te ayuda a descubrir primero lo que otros ya construyeron.</p>
              <p className="mt-4 text-sm font-medium">Programa lo que realmente necesitas, no lo que ya existe.</p>
            </div>
            <Card className="gap-0 p-0">
              <div className="border-b border-border p-5 sm:p-6">
                <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Empezar desde cero</p>
                <div className="mt-4 flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
                  <span className="rounded-md border border-border px-2.5 py-1.5">Idea</span><ArrowRight className="size-3.5" aria-hidden="true" />
                  <span className="rounded-md border border-border px-2.5 py-1.5">Generar</span><ArrowRight className="size-3.5" aria-hidden="true" />
                  <span className="rounded-md border border-border px-2.5 py-1.5">Corregir e iterar</span>
                </div>
              </div>
              <div className="bg-muted/45 p-5 sm:p-6">
                <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide"><Blocks className="size-4" aria-hidden="true" /> Con OpenMeld</p>
                <div className="mt-4 flex flex-wrap items-center gap-2 text-sm font-medium">
                  {["Descubre", "Adapta", "Valida", "Decide"].map((paso, i) => (
                    <span key={paso} className="flex items-center gap-2">
                      {i > 0 && <ArrowRight className="size-3.5 text-muted-foreground" aria-hidden="true" />}
                      <span className={`rounded-md border px-2.5 py-1.5 ${i === 3 ? "border-primary bg-primary text-primary-foreground" : "border-border bg-background"}`}>{paso}</span>
                    </span>
                  ))}
                </div>
                <p className="mt-4 text-xs leading-relaxed text-muted-foreground">Si necesitas seguir programando con IA, tendrás una base evaluada y una dirección más clara.</p>
              </div>
            </Card>
          </section>

          <section id="como-funciona" className="scroll-mt-8 border-t border-border py-12 sm:py-16">
            <div className="mb-7">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-foreground">Cómo funciona</p>
              <h2 className="mt-2 text-3xl font-semibold tracking-tight">Tu idea. El trabajo de los agentes.</h2>
              <p className="mt-2 text-sm text-muted-foreground">Tú tomas las decisiones importantes. Los agentes se encargan del trabajo técnico.</p>
            </div>
            <ol className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {PASOS.map(({ titulo, texto, icono: Icono }, i) => (
                <li key={titulo}>
                  <Card className="h-full gap-3 p-5">
                    <div className="flex items-center justify-between"><span className="grid size-10 place-items-center rounded-lg bg-muted"><Icono className="size-5" aria-hidden="true" /></span><span className="text-xs tabular-nums text-muted-foreground">{String(i + 1).padStart(2, "0")}</span></div>
                    <h3 className="mt-2 text-base font-semibold">{titulo}</h3>
                    <p className="text-sm leading-relaxed text-muted-foreground">{texto}</p>
                  </Card>
                </li>
              ))}
            </ol>
          </section>

          <section className="mb-14 rounded-2xl bg-primary px-6 py-9 text-primary-foreground sm:mb-20 sm:flex sm:items-center sm:justify-between sm:gap-8 sm:px-10">
            <div>
              <h2 className="text-2xl font-semibold tracking-tight sm:text-3xl">El siguiente paso es tuyo.</h2>
              <p className="mt-2 max-w-xl text-sm leading-relaxed opacity-80">Explora una base, revisa sus pruebas y decide si te sirve o si quieres seguir desarrollándola. Antes de comercializarla, revisa las licencias y los pendientes de seguridad.</p>
            </div>
            <Button variant="secondary" size="lg" className="mt-5 h-11 gap-2 px-5 sm:mt-0" onClick={() => document.getElementById("desc")?.focus()}>Comenzar a descubrir <ArrowRight aria-hidden="true" /></Button>
          </section>
        </div>
      </main>

      <SiteFooter/>
    </div>
  );
}
