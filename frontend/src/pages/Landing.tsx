import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, ArrowUpRight, Download, Monitor } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import "./Landing.css";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";

const RELEASES = "https://github.com/felipevillamil200/openmeld/releases/latest";
const RELEASE = "https://github.com/felipevillamil200/openmeld/releases/tag/v0.1.0-alpha";

const HERO =
  "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=2000&q=85";

const sistema = [
  {
    titulo: "1 · Cuentas",
    texto: "Una frase. Composer tipo Codex. Modo prueba o tu Cursor/Gemini.",
    img: "/shots/sistema-inicio.jpg",
    alt: "Pantalla inicio OpenMeld con composer",
  },
  {
    titulo: "2 · Entrevista",
    texto: "Preguntas cortas en burbujas. Tú decides el tono del negocio.",
    img: "/shots/sistema-entrevista.jpg",
    alt: "Entrevista del proyecto en OpenMeld",
  },
  {
    titulo: "3 · Busca y prueba",
    texto: "Agentes buscan open source, eliges base, adaptamos y validamos.",
    img: "/shots/sistema-buscar.jpg",
    alt: "Flujo de búsqueda en un proyecto OpenMeld",
  },
];

const deska = [
  {
    titulo: "Panel estado",
    texto: "Mira agentes, veredicto y enlace a la vista previa desde Deska.",
    img: "/shots/deska-estado.jpg",
    alt: "Panel OpenMeld estado en Deska",
  },
  {
    titulo: "Panel licencias",
    texto: "MIT, GPL y modo comercial/personal con veredicto claro.",
    img: "/shots/deska-licencias.jpg",
    alt: "Panel OpenMeld licencias en Deska",
  },
];

function Cta({
  to,
  href,
  children,
  variant = "default",
}: {
  to?: string;
  href?: string;
  children: ReactNode;
  variant?: "default" | "outline" | "secondary";
}) {
  const cls = buttonVariants({ size: "lg", variant, className: "oml-cta om-press" });
  if (to) return <Link to={to} className={cls}>{children}</Link>;
  return (
    <a href={href} className={cls} target="_blank" rel="noreferrer">
      {children}
    </a>
  );
}

export default function Landing() {
  return (
    <div className="oml">
      <SiteHeader />
      <main>
        <section className="oml-hero" aria-labelledby="oml-title">
          <div className="oml-hero-media" aria-hidden="true">
            <img src={HERO} alt="" className="oml-hero-photo" />
            <div className="oml-hero-scrim" />
          </div>
          <div className="oml-hero-inner oml-shell">
            <a href={RELEASE} className="oml-release" target="_blank" rel="noreferrer">
              <Badge variant="secondary">v0.1.0-alpha</Badge>
              Deskathon 2026 · MVP tiendas
              <ArrowUpRight size={14} aria-hidden="true" />
            </a>
            <p className="oml-hook">Gancho</p>
            <h1 id="oml-title">
              Antes de quemar tokens,
              <span>descubre si el código ya existe.</span>
            </h1>
            <p className="oml-lead">
              OpenMeld es el sistema: describes tu tienda → buscamos open source → eliges →
              adaptamos → pruebas. En tu PC (.exe) o en el navegador. Sin reinventar el stack.
            </p>
            <div className="oml-actions">
              <Cta to="/inicio">
                Abrir el sistema <ArrowRight aria-hidden="true" />
              </Cta>
              <Cta href={RELEASES} variant="secondary">
                <Download aria-hidden="true" /> Descargar .exe
              </Cta>
            </div>
          </div>
        </section>

        <section className="oml-strip" aria-label="Propuesta">
          <div className="oml-shell oml-strip-inner">
            <span>
              <strong>Qué soluciona:</strong> vibe coding que reinventa lo que ya está en GitHub.
            </span>
            <span>
              <strong>Propuesta:</strong> ensamblar open source con agentes, licencia a la vista.
            </span>
            <span>
              <strong>Entrega:</strong> base que abre + zip. Local-first.
            </span>
          </div>
        </section>

        <section id="sistema" className="oml-shell oml-section">
          <p className="oml-kicker">El sistema</p>
          <h2>Así se usa. Fotos reales.</h2>
          <p className="oml-section-lead">
            No es marketing inventado: son capturas del flujo OpenMeld (composer → entrevista →
            búsqueda).
          </p>
          <div className="oml-shots">
            {sistema.map((s, i) => (
              <article key={s.titulo} className={`oml-shot oml-rise oml-rise-${i + 1}`}>
                <figure>
                  <img src={s.img} alt={s.alt} loading="lazy" decoding="async" />
                </figure>
                <div>
                  <h3>{s.titulo}</h3>
                  <p>{s.texto}</p>
                </div>
              </article>
            ))}
          </div>
          <div className="oml-actions oml-actions-pad">
            <Cta to="/inicio">
              Probar el flujo <ArrowRight aria-hidden="true" />
            </Cta>
          </div>
        </section>

        <section id="deska" className="oml-band">
          <div className="oml-shell oml-section">
            <p className="oml-kicker">En Deska</p>
            <h2>Paneles dentro del canvas.</h2>
            <p className="oml-section-lead">
              Estado del proyecto y revisión de licencias — glass y outline como el resto de Deska.
            </p>
            <div className="oml-deska-grid">
              {deska.map((d) => (
                <article key={d.titulo} className="oml-deska-card oml-rise">
                  <img src={d.img} alt={d.alt} loading="lazy" decoding="async" />
                  <h3>{d.titulo}</h3>
                  <p>{d.texto}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="descargar" className="oml-shell oml-section oml-dl">
          <div className="oml-dl-copy oml-glass-panel">
            <p className="oml-kicker">Escritorio</p>
            <h2>El sistema en tu PC.</h2>
            <p>
              Descarga el instalador y corre OpenMeld local: backend, agentes y tokens en tu
              máquina. Eso es el producto — no una página de precios ni un “nosotros”.
            </p>
            <div className="oml-actions">
              <Cta href={RELEASES}>
                <Monitor aria-hidden="true" /> Windows .exe
              </Cta>
              <Cta href={RELEASES} variant="outline">
                Linux / Mac
              </Cta>
              <Cta to="/inicio" variant="secondary">
                Abrir en navegador
              </Cta>
            </div>
            <p className="oml-note">
              Si el Release aún no tiene asset: <code>cd desktop && npm run dist:win</code>
            </p>
          </div>
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
