import { Link } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  CheckCircle2,
  Download,
  GitBranch,
  Inbox,
  Monitor,
  Package,
  ShieldCheck,
  Store,
  Truck,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import "./Landing.css";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";

const GITHUB = "https://github.com/felipevillamil200/openmeld";
const RELEASE = GITHUB + "/releases/tag/v0.1.0-alpha";
const RELEASES = GITHUB + "/releases/latest";
const WIKI = GITHUB + "/wiki";
const DEMO_WEB = "https://openforge-web-rl1g.onrender.com";

const pasos = [
  { n: "01", t: "Cuentas", d: "Una frase. Preguntas cortas si hace falta." },
  { n: "02", t: "Busca", d: "Repos open source reales, licencia y riesgo." },
  { n: "03", t: "Eliges", d: "Tú decides la base. Sin magia." },
  { n: "04", t: "Prueba", d: "Marca, que abra, zip o vista previa." },
];

export default function Landing() {
  return (
    <div className="oml">
      <SiteHeader />
      <main>
        {/* Codex / ChatGPT-like: blanco, producto al centro, sin héroe comercial oscuro */}
        <section className="oml-codex oml-shell" aria-labelledby="oml-title">
          <div className="oml-codex-copy oml-rise">
            <a href={RELEASE} className="oml-release" target="_blank" rel="noreferrer">
              <Badge variant="outline">v0.1.0-alpha</Badge>
              <span>Deskathon 2026 · MVP tiendas</span>
              <ArrowUpRight size={14} aria-hidden="true" />
            </a>
            <p className="oml-scope">
              Scope: <strong>tienda en línea</strong> para un negocio real. Flujo tipo asistente — no chat vacío.
            </p>
            <h1 id="oml-title">
              OpenMeld
              <span>Arma tu producto sobre código que ya existe.</span>
            </h1>
            <p className="oml-lead">
              Como un Codex para tu negocio: describes, buscamos open source, eliges, adaptamos y
              validamos — en tu PC, con shadcn.
            </p>
            <div className="oml-actions">
              <Link to="/inicio" className={buttonVariants({ size: "lg", className: "oml-cta" })}>
                Abrir en el navegador <ArrowRight aria-hidden="true" />
              </Link>
              <a
                href={RELEASES}
                className={buttonVariants({ size: "lg", variant: "outline", className: "oml-cta oml-cta-outline" })}
                target="_blank"
                rel="noreferrer"
              >
                <Download aria-hidden="true" /> Descargar .exe / app
              </a>
            </div>
            <p className="oml-note">
              Windows: instalador NSIS · Linux: AppImage/deb · Mac: DMG. Si aún no hay asset en el
              release, usa <code>cd desktop && npm start</code> o el demo web.
            </p>
          </div>

          <div className="oml-product oml-rise" aria-label="Vista del producto">
            <div className="oml-product-chrome">
              <span className="oml-dots" aria-hidden="true">
                <i />
                <i />
                <i />
              </span>
              <span className="oml-product-title">OpenMeld · inicio</span>
            </div>
            <div className="oml-product-body">
              <p className="oml-product-kicker">¿Qué quieres construir hoy?</p>
              <div className="oml-fake-composer">
                <p>Ej. Una tienda en línea para SportZone…</p>
                <div className="oml-fake-bar">
                  <Badge variant="secondary">Prueba</Badge>
                  <Badge variant="outline">Cursor</Badge>
                  <Badge variant="outline">Gemini</Badge>
                  <span className="oml-fake-send" aria-hidden="true">
                    <ArrowRight size={16} />
                  </span>
                </div>
              </div>
              <div className="oml-chips">
                <span>SportZone</span>
                <span>Café de altura</span>
                <span>Papelería</span>
              </div>
            </div>
          </div>
        </section>

        <section className="oml-download-band" id="descargar">
          <div className="oml-shell oml-download-inner">
            <div>
              <p className="oml-kicker">Escritorio</p>
              <h2>En tu PC. Tokens tuyos.</h2>
              <p>Local-first: backend + agentes en tu máquina. El instalador empaqueta la app Electron.</p>
            </div>
            <div className="oml-dl-actions">
              <a href={RELEASES} className={buttonVariants({ size: "lg", className: "oml-cta" })} target="_blank" rel="noreferrer">
                <Monitor aria-hidden="true" /> Windows (.exe)
              </a>
              <a href={RELEASES} className={buttonVariants({ size: "lg", variant: "secondary", className: "oml-cta" })} target="_blank" rel="noreferrer">
                Linux / Mac
              </a>
              <a href={DEMO_WEB} className={buttonVariants({ size: "lg", variant: "ghost", className: "oml-cta" })} target="_blank" rel="noreferrer">
                Demo web <ArrowUpRight aria-hidden="true" />
              </a>
            </div>
          </div>
        </section>

        <section className="oml-shell oml-section">
          <p className="oml-kicker">01 / Qué hace</p>
          <h2>Flujo de producto, no monólogo de IA.</h2>
          <p className="oml-section-lead">
            Base visual: <strong>shadcn/ui</strong> (blocks, themes, components). Sin look agrícola.
          </p>
          <ol className="oml-steps">
            {pasos.map((p) => (
              <li key={p.n} className="oml-step">
                <span>{p.n}</span>
                <h3>{p.t}</h3>
                <p>{p.d}</p>
              </li>
            ))}
          </ol>
        </section>

        <section className="oml-shell oml-section oml-why">
          <div>
            <p className="oml-kicker">02 / Impacto</p>
            <h2>Menos tokens. Más base propia.</h2>
          </div>
          <div className="oml-why-copy">
            <p>
              Mentamos tiendas (SportZone, barrio, entregas) solo como <em>ejemplos del MVP</em>, no
              como marketplace. El héroe es el producto: composer → entrevista → búsqueda → entrega.
            </p>
            <ul className="oml-scene-list">
              <li>
                <Inbox size={18} strokeWidth={1.6} aria-hidden="true" /> Asistente tipo Codex en blanco zinc
              </li>
              <li>
                <GitBranch size={18} strokeWidth={1.6} aria-hidden="true" /> Open source real, no inventar el stack
              </li>
              <li>
                <Package size={18} strokeWidth={1.6} aria-hidden="true" /> Licencias y prueba antes del zip
              </li>
              <li>
                <ShieldCheck size={18} strokeWidth={1.6} aria-hidden="true" /> Glass chrome estilo Deska donde aporta
              </li>
            </ul>
            <div className="oml-impact-row">
              <span>
                <Store size={16} aria-hidden="true" /> Comercial
              </span>
              <span>
                <Truck size={16} aria-hidden="true" /> Más verticales pronto
              </span>
            </div>
            <a href={WIKI} target="_blank" rel="noreferrer" className="oml-text-action">
              Filosofía <ArrowUpRight size={15} aria-hidden="true" />
            </a>
          </div>
        </section>

        <section id="precios" className="oml-shell oml-section">
          <p className="oml-kicker">03 / Precios</p>
          <h2>Alpha ahora. Créditos después.</h2>
          <div className="oml-price-row">
            <div className="oml-price">
              <Badge variant="outline">Ahora</Badge>
              <h3>Deskathon</h3>
              <p className="oml-price-tag">Gratis en demo / PC</p>
              <ul>
                {["Flujo tienda completo", "Modo prueba", "Paneles Deska"].map((x) => (
                  <li key={x}>
                    <CheckCircle2 size={16} aria-hidden="true" /> {x}
                  </li>
                ))}
              </ul>
              <Link to="/inicio" className={buttonVariants({ size: "lg", className: "oml-cta" })}>
                Probar <ArrowRight aria-hidden="true" />
              </Link>
            </div>
            <div className="oml-price oml-price-soon">
              <Badge variant="secondary">Próximamente</Badge>
              <h3>Créditos</h3>
              <p className="oml-price-tag">Por definir</p>
              <ul>
                {["Tope de tokens", "Presupuesto por proyecto"].map((x) => (
                  <li key={x}>
                    <CheckCircle2 size={16} aria-hidden="true" /> {x}
                  </li>
                ))}
              </ul>
              <Link to="/precio" className={buttonVariants({ variant: "outline", size: "lg", className: "oml-cta" })}>
                Detalle <ArrowRight aria-hidden="true" />
              </Link>
            </div>
          </div>
        </section>

        <section className="oml-shell oml-final-wrap">
          <div className="oml-final">
            <div>
              <p className="oml-kicker">Don't reinvent</p>
              <h2>
                Assemble.
                <br />
                En tu máquina.
              </h2>
              <p>shadcn en el sistema. Descarga el escritorio o abre el flujo en el navegador.</p>
              <div className="oml-actions">
                <a href={RELEASES} className={buttonVariants({ size: "lg", variant: "secondary", className: "oml-cta" })} target="_blank" rel="noreferrer">
                  <Download aria-hidden="true" /> Descargar
                </a>
                <Link to="/inicio" className={buttonVariants({ size: "lg", variant: "outline", className: "oml-cta" })}>
                  Abrir web <ArrowRight aria-hidden="true" />
                </Link>
              </div>
            </div>
          </div>
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
