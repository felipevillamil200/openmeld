/**
 * UI ledger (loop refs → lock → paste):
 * - Cal.com float pill geometry + dark glass over photo hero (matches scene); light glass after scroll.
 * - Codex: white/#f5f5f7 stage, centered product, hairline chrome.
 * - Deska: deep product frame 0 18px 48px + glass cards blur(24) saturate(1.15).
 * - Linear: multi-layer button shadows + inset highlight.
 * - Resend: gradient clipped headline + radial section atmosphere.
 * Reject: pricing, nosotros, FAQ, flat white sticky nav on dark hero, fake Codex mock.
 */
import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Download, Monitor } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { Reveal } from "@/components/Reveal";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";
import "./Landing.css";

const RELEASES = "https://github.com/felipevillamil200/openmeld/releases/latest";
const RELEASE = "https://github.com/felipevillamil200/openmeld/releases/tag/v0.1.0-alpha";
const HERO =
  "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=2200&q=85";

const shots = [
  {
    k: "01",
    t: "Composer",
    d: "Una frase. Como Codex: canvas blanco, prompt al centro.",
    src: "/shots/sistema-inicio.jpg",
    alt: "OpenMeld inicio — composer tipo Codex",
  },
  {
    k: "02",
    t: "Entrevista",
    d: "Preguntas en burbujas. Tú defines el negocio.",
    src: "/shots/sistema-entrevista.jpg",
    alt: "OpenMeld entrevista del proyecto",
  },
  {
    k: "03",
    t: "Búsqueda",
    d: "Agentes buscan open source y te dejan elegir.",
    src: "/shots/sistema-buscar.jpg",
    alt: "OpenMeld búsqueda de bases",
  },
];

const deska = [
  {
    t: "Estado",
    d: "Agentes y veredicto en el canvas Deska.",
    src: "/shots/deska-estado.jpg",
    alt: "Panel OpenMeld estado en Deska",
  },
  {
    t: "Licencias",
    d: "MIT / GPL · personal o comercial.",
    src: "/shots/deska-licencias.jpg",
    alt: "Panel OpenMeld licencias en Deska",
  },
  {
    t: "Marketplace",
    d: "Los paneles viven junto a tus tools.",
    src: "/shots/deska-marketplace.jpg",
    alt: "Marketplace Deska con paneles OpenMeld",
  },
];

function Btn({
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
  const cls = buttonVariants({ size: "lg", variant, className: "oml-cta" });
  if (to)
    return (
      <Link to={to} className={cls}>
        {children}
      </Link>
    );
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
        {/* 1 · Héroe escena — agarra atención */}
        <section className="oml-hero" aria-labelledby="oml-title">
          <div className="oml-hero-media" aria-hidden="true">
            <img src={HERO} alt="" className="oml-hero-photo" />
            <div className="oml-hero-scrim" />
          </div>
          <div className="oml-hero-inner oml-shell">
            <a className="oml-release" href={RELEASE} target="_blank" rel="noreferrer">
              <Badge variant="secondary">v0.1.0-alpha</Badge>
              Deskathon · MVP tiendas
            </a>
            <h1 id="oml-title">
              Antes de quemar tokens,
              <em>mira si el código ya existe.</em>
            </h1>
            <p className="oml-lead">
              <strong>Qué soluciona:</strong> reinventar stacks con IA.
              <br />
              <strong>Propuesta:</strong> ensamblar open source con agentes, en tu PC.
            </p>
            <div className="oml-actions">
              <Btn to="/inicio">
                Abrir el sistema <ArrowRight aria-hidden="true" />
              </Btn>
              <Btn href={RELEASES} variant="secondary">
                <Download aria-hidden="true" /> Descargar .exe
              </Btn>
            </div>
          </div>
        </section>

        {/* 2 · Escenario Codex — producto al centro (no mock inventado: foto real) */}
        <section className="oml-codex-stage" aria-labelledby="codex-title">
          <div className="oml-shell">
            <Reveal>
              <p className="oml-kicker">El sistema</p>
              <h2 id="codex-title">¿Qué quieres construir hoy?</h2>
              <p className="oml-section-lead">
                Misma piel que Codex: blanco, prompt grande, cero dashboard. Esto es captura real de
                OpenMeld.
              </p>
            </Reveal>
            <Reveal delay={80}>
              <div className="oml-codex-wrap">
                <Link to="/inicio" className="oml-codex-frame" aria-label="Abrir OpenMeld">
                  <span className="oml-codex-chrome">
                    <i />
                    <i />
                    <i />
                    <span>openmeld · inicio</span>
                  </span>
                  <img src="/shots/sistema-inicio.jpg" alt="Composer OpenMeld en uso" />
                </Link>
                <Link to="/inicio" className="oml-codex-cta">
                  Entrar al flujo <ArrowRight size={16} aria-hidden="true" />
                </Link>
              </div>
            </Reveal>
          </div>
        </section>

        {/* 3 · Prueba visual del flujo */}
        <section id="sistema" className="oml-shell oml-section">
          <Reveal>
            <p className="oml-kicker">Así se usa</p>
            <h2>Tres pantallas. Cero humo.</h2>
          </Reveal>
          <div className="oml-flow">
            {shots.map((s, i) => (
              <Reveal key={s.k} delay={i * 70}>
                <article className="oml-flow-item">
                  <figure>
                    <img src={s.src} alt={s.alt} loading="lazy" decoding="async" />
                  </figure>
                  <div className="oml-flow-copy">
                    <span>{s.k}</span>
                    <h3>{s.t}</h3>
                    <p>{s.d}</p>
                  </div>
                </article>
              </Reveal>
            ))}
          </div>
        </section>

        {/* 4 · Deska */}
        <section id="deska" className="oml-band">
          <div className="oml-shell oml-section">
            <Reveal>
              <p className="oml-kicker">En Deska</p>
              <h2>Paneles en el canvas.</h2>
              <p className="oml-section-lead">Glass + outline como el resto de Deska. Capturas reales.</p>
            </Reveal>
            <div className="oml-deska">
              {deska.map((d, i) => (
                <Reveal key={d.t} delay={i * 60}>
                  <article className="oml-deska-card">
                    <img src={d.src} alt={d.alt} loading="lazy" decoding="async" />
                    <h3>{d.t}</h3>
                    <p>{d.d}</p>
                  </article>
                </Reveal>
              ))}
            </div>
          </div>
        </section>

        {/* 5 · Solo el sistema en .exe */}
        <section id="descargar" className="oml-band oml-band--dl">
          <div className="oml-shell oml-section">
            <Reveal>
              <div className="oml-dl">
                <div>
                  <p className="oml-kicker">Escritorio</p>
                  <h2>El sistema en tu máquina.</h2>
                  <p>
                    .exe / AppImage / DMG. Backend y agentes locales. No hay “quiénes somos” ni precios
                    aquí: solo el producto.
                  </p>
                </div>
                <div className="oml-actions">
                  <Btn href={RELEASES}>
                    <Monitor aria-hidden="true" /> Windows .exe
                  </Btn>
                  <Btn href={RELEASES} variant="outline">
                    Linux / Mac
                  </Btn>
                  <Btn to="/inicio" variant="secondary">
                    Navegador
                  </Btn>
                </div>
              </div>
            </Reveal>
          </div>
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
