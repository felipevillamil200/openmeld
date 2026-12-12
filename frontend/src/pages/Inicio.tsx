import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, CheckCircle2 } from "lucide-react";
import "@fontsource/syne/600.css";
import "@fontsource/syne/700.css";
import "@fontsource-variable/outfit";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { api, type Modo } from "../api";
import ConectarIA, { type EleccionIA } from "@/components/ConectarIA";
import "./Inicio.css";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";

const EJEMPLOS = [
  { titulo: "Tienda deportiva", texto: "Una tienda sencilla para mi negocio de artículos deportivos, SportZone." },
  { titulo: "Marca de café", texto: "Una página para mi marca de café de altura." },
  { titulo: "Papelería", texto: "Un catálogo claro para mi papelería, con carrito." },
];

const PASOS = [
  { titulo: "Cuéntanos", texto: "Qué vendes y cómo quieres que se sienta." },
  { titulo: "Buscamos", texto: "Miramos algo ya hecho que se parezca." },
  { titulo: "Eliges", texto: "Te mostramos opciones y tú escoges." },
  { titulo: "Lo dejamos cerca", texto: "Le ponemos tu nombre y vemos que abra." },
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
    document.title = "OpenMeld — Antes de programar";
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
    <div className="openmeld-home">
      <div className="om-sky" aria-hidden="true">
        <span className="om-blob om-blob-a" />
        <span className="om-blob om-blob-b" />
        <svg className="om-grain" xmlns="http://www.w3.org/2000/svg">
          <filter id="om-grain-filter">
            <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" stitchTiles="stitch" />
          </filter>
          <rect width="100%" height="100%" filter="url(#om-grain-filter)" />
        </svg>
      </div>
      <SiteHeader />

      <main>
        <section className="om-hero" aria-labelledby="hero-titulo">
          <div className="om-hero-grid">
            <div className="om-hero-copy om-rise">
              <svg className="om-mark" viewBox="0 0 420 200" aria-hidden="true">
                <defs>
                  <radialGradient id="om-meld" cx="40%" cy="45%" r="60%">
                    <stop offset="0%" stopColor="var(--om-wash-a)" />
                    <stop offset="100%" stopColor="var(--om-wash-b)" stopOpacity="0.15" />
                  </radialGradient>
                </defs>
                <circle cx="155" cy="100" r="72" fill="url(#om-meld)" />
                <circle cx="245" cy="100" r="72" fill="var(--om-wash-b)" opacity="0.55" />
                <circle cx="155" cy="100" r="72" fill="none" stroke="currentColor" strokeWidth="1.25" />
                <circle cx="245" cy="100" r="72" fill="none" stroke="currentColor" strokeWidth="1.25" />
              </svg>
              <p className="om-kicker">Para tu negocio</p>
              <h1 id="hero-titulo">Antes de programar,<br />mira lo que ya existe.</h1>
              <p className="om-lead">Describe tu negocio en una frase. Lo acercamos a algo que ya está hecho.</p>
              <div className="om-chips" aria-label="Ideas para comenzar">
                <span className="om-chips-label">Por ejemplo</span>
                {EJEMPLOS.map(({ titulo, texto }) => (
                  <Button type="button" variant="outline" size="sm" className="om-chip" key={titulo} disabled={enviando} onClick={() => elegirEjemplo(texto)}>
                    {titulo}
                  </Button>
                ))}
              </div>
            </div>

            <Card id="empezar" className="om-form om-rise om-rise-2 gap-0 overflow-visible border-0 p-4 shadow-none ring-0 sm:p-5">
              <form onSubmit={empezar} aria-busy={enviando} className="space-y-4">
                <div>
                  <label className="om-label text-base font-medium" htmlFor="desc">Cuéntanos tu negocio</label>
                  <textarea id="desc" className="om-textarea mt-2 w-full resize-y rounded-xl border p-3.5 text-sm leading-relaxed" rows={3} value={descripcion} onChange={(e) => setDescripcion(e.target.value)} placeholder="Vendo… y quiero una página sencilla." disabled={enviando} aria-describedby="om-alcance" />
                </div>
                <fieldset className="min-w-0">
                  <legend className="mb-2 text-xs font-medium text-muted-foreground">¿Para qué la quieres?</legend>
                  <div className="grid grid-cols-2 gap-1 rounded-xl bg-muted p-1">
                    {(["comercial", "personal"] as Modo[]).map((m) => (
                      <label key={m} className={`om-mode relative flex min-h-10 cursor-pointer items-center justify-center gap-2 rounded-lg px-2 py-2 text-center text-sm transition-colors ${modo === m ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"}`}>
                        <input className="sr-only" type="radio" name="modo" value={m} checked={modo === m} onChange={() => setModo(m)} disabled={enviando} />
                        {modo === m && <CheckCircle2 className="size-4 shrink-0" aria-hidden="true" />}
                        <span>{m === "comercial" ? "Uso comercial" : "Uso personal"}</span>
                      </label>
                    ))}
                  </div>
                  <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{modo === "comercial" ? "Pensado para vender. Revisamos que se pueda usar en un negocio." : "Para ti o para practicar. Hay más opciones, y te avisamos las condiciones."}</p>
                </fieldset>
                <ConectarIA valor={iaElegida} onElegir={setIaElegida} disabled={enviando} />
                {error && <p role="alert" className="rounded-lg border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive">{error}</p>}
                <div className="flex flex-col-reverse gap-3 border-t border-border pt-4 sm:flex-row sm:items-center sm:justify-between">
                  <p id="om-alcance" className="text-xs leading-relaxed text-muted-foreground">Por ahora, tiendas para negocios pequeños.</p>
                  <Button type="submit" size="lg" className="om-cta h-11 w-full gap-2 text-sm sm:w-auto sm:px-5" disabled={descripcion.trim().length < 10 || enviando}>
                    {enviando ? "Iniciando proyecto…" : "Descubrir soluciones"}<ArrowRight aria-hidden="true" />
                  </Button>
                </div>
              </form>
            </Card>
          </div>
        </section>

        <div className="om-shell">
          <p className="om-franja">
            <span>Algo que ya existe</span>
            <span>Tú ves por qué se eligió</span>
            <span>Te lo llevas</span>
          </p>

          <section id="por-que" className="om-porque">
            <div>
              <p className="om-kicker">Por qué así</p>
              <h2>Tu idea no tiene que nacer en blanco.</h2>
              <p>Pedir que lo armen todo desde cero da muchas vueltas. Aquí partes de algo que ya funciona y lo acercamos a lo que vendes.</p>
              <p><strong>Tú decides. Nosotros hacemos el trabajo pesado.</strong></p>
            </div>
            <div className="om-contraste">
              <div>
                <h3>Desde cero</h3>
                <p>Contar la idea, esperar, corregir, y volver a empezar.</p>
              </div>
              <div>
                <h3>Con OpenMeld</h3>
                <p>Cuentas, miramos, eliges y lo dejamos parecido a tu negocio.</p>
              </div>
            </div>
          </section>

          <section id="como-funciona" className="om-como">
            <p className="om-kicker">Cómo va</p>
            <h2>Cuatro pasos, en castellano llano.</h2>
            <p>Sin letras chicas. Tú respondes; el resto avanza solo.</p>
            <ol className="om-pasos">
              {PASOS.map(({ titulo, texto }, i) => (
                <li key={titulo}>
                  <span>{String(i + 1).padStart(2, "0")}</span>
                  <h3>{titulo}</h3>
                  <p>{texto}</p>
                </li>
              ))}
            </ol>
          </section>

          <section className="om-cierre">
            <div>
              <h2>Cuando quieras, empezamos.</h2>
              <p>Una frase sobre tu negocio basta para el primer paso.</p>
            </div>
            <Button type="button" size="lg" className="h-11 shrink-0 gap-2 px-5" onClick={() => document.getElementById("desc")?.focus()}>
              Comenzar a descubrir <ArrowRight aria-hidden="true" />
            </Button>
          </section>
        </div>
      </main>

      <SiteFooter />
    </div>
  );
}
