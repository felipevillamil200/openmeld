import { Link } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  CheckCircle2,
  Search,
  ShieldCheck,
  Compass,
  Sparkles,
  Store,
  Truck,
  UserRound,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import "./Landing.css";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";

const GITHUB = "https://github.com/felipevillamil200/openmeld";
const WIKI = GITHUB + "/wiki";
const RELEASE = GITHUB + "/releases/tag/v0.1.0-alpha";

const HERO_IMG =
  "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=2000&q=85";
const SCENE_SHOES =
  "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1600&q=85";
const SCENE_TRUCK =
  "https://images.unsplash.com/photo-1601584115197-04ecc0da31d7?auto=format&fit=crop&w=1600&q=85";

const pasos = [
  { nombre: "Cuentas", texto: "Una frase del negocio. Preguntas cortas si hace falta.", icono: Sparkles },
  { nombre: "Busca", texto: "Repos open source reales: estrellas, licencia, riesgo.", icono: Search },
  { nombre: "Eliges", texto: "Tú decides la base. Sin magia oculta.", icono: Compass },
  { nombre: "Prueba", texto: "Marca, textos, que abra. Zip o vista previa.", icono: ShieldCheck },
];

function Empezar({ texto = "Probar OpenMeld", secundario = false }: { texto?: string; secundario?: boolean }) {
  return (
    <Link
      to="/inicio"
      className={buttonVariants({
        size: "lg",
        variant: secundario ? "secondary" : "default",
        className: "oml-cta",
      })}
    >
      {texto}
      <ArrowRight aria-hidden="true" />
    </Link>
  );
}

export default function Landing() {
  return (
    <div className="oml">
      <SiteHeader />
      <main>
        {/* Hero: escena full-bleed — no cards, una foto, scope claro */}
        <section className="oml-hero-scene" aria-labelledby="oml-title">
          <div className="oml-hero-media" aria-hidden="true">
            <img src={HERO_IMG} alt="" className="oml-hero-photo" />
            <div className="oml-hero-scrim" />
          </div>
          <div className="oml-hero-copy oml-shell oml-rise">
            <a href={RELEASE} className="oml-release" target="_blank" rel="noreferrer">
              <Badge variant="secondary">v0.1.0-alpha</Badge>
              <span>Deskathon 2026 · MVP tiendas</span>
              <ArrowUpRight size={14} aria-hidden="true" />
            </a>
            <p className="oml-scope">
              Scope hoy: <strong>tienda en línea</strong> para un negocio real (SportZone, café, barrio).
              No es un chat vacío.
            </p>
            <h1 id="oml-title">
              OpenMeld.
              <span> El código ya existe. Ármalo a tu marca.</span>
            </h1>
            <p className="oml-lead">
              Buscamos open source, evaluamos licencias, adaptamos y probamos — antes de quemar tokens
              reinventando lo que ya está escrito.
            </p>
            <div className="oml-actions">
              <Empezar />
              <a href="#escena" className="oml-text-action oml-text-on-dark">
                Ver la escena <ArrowRight size={16} aria-hidden="true" />
              </a>
            </div>
          </div>
        </section>

        <section className="oml-strip" aria-label="Principios">
          <div className="oml-shell oml-strip-inner">
            <span>Descubre antes de generar.</span>
            <span>Reutiliza antes de reinventar.</span>
            <span>Valida antes de entregar.</span>
          </div>
        </section>

        {/* Escena editorial: foto grande + copy — no grid de 3 cards */}
        <section id="escena" className="oml-scene oml-shell">
          <div className="oml-scene-copy oml-rise">
            <p className="oml-kicker">01 / Qué resuelve</p>
            <h2>De una idea de negocio a una base que abre.</h2>
            <p>
              Entrevista → GitHub → eliges → adaptamos → pruebas → zip. Para el dueño de la tienda, no
              para un prompt infinito.
            </p>
            <ul className="oml-scene-list">
              <li>
                <CheckCircle2 size={18} aria-hidden="true" /> Personal o comercial, con licencia a la vista
              </li>
              <li>
                <CheckCircle2 size={18} aria-hidden="true" /> Candidatos reales, no “magia”
              </li>
              <li>
                <CheckCircle2 size={18} aria-hidden="true" /> Impacto: menos tokens tirados, más producto propio
              </li>
            </ul>
            <Empezar texto="Empezar con mi idea" />
          </div>
          <figure className="oml-scene-frame oml-rise">
            <img src={SCENE_SHOES} alt="Calzado deportivo — ejemplo SportZone" />
            <figcaption>
              <Store size={16} aria-hidden="true" /> SportZone · catálogo sobre base open source
            </figcaption>
          </figure>
        </section>

        <section className="oml-process">
          <div className="oml-shell oml-section">
            <p className="oml-kicker">02 / Cómo funciona</p>
            <h2>Tu decisión. Trabajo de agentes.</h2>
            <p className="oml-section-lead">Cuatro pasos. Sin monstruos. Sin inventar el stack desde cero.</p>
            <ol className="oml-steps">
              {pasos.map(({ nombre, texto, icono: Icono }, i) => (
                <li key={nombre} className="oml-step oml-rise">
                  <span className="oml-step-num">0{i + 1}</span>
                  <Icono size={22} aria-hidden="true" />
                  <h3>{nombre}</h3>
                  <p>{texto}</p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        <section className="oml-shell oml-section oml-split-media">
          <figure className="oml-bleed-photo oml-rise">
            <img src={SCENE_TRUCK} alt="Camión de entregas en ruta" />
          </figure>
          <div className="oml-split-copy oml-rise">
            <p className="oml-kicker">03 / Casos</p>
            <h2>Zapatos. Barrio. Entregas.</h2>
            <p>
              Misma idea, distinto vertical. Fotos de comercio real — no renders genéricos ni mascotas
              infantiles.
            </p>
            <div className="oml-impact-row">
              <span>
                <UserRound size={16} aria-hidden="true" /> Personal
              </span>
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
          <p className="oml-kicker">04 / Precios</p>
          <h2>Alpha ahora. Planes claros después.</h2>
          <div className="oml-price-row">
            <div className="oml-price">
              <Badge variant="outline">Ahora</Badge>
              <h3>Prototipo Deskathon</h3>
              <p className="oml-price-tag">Gratis en demo</p>
              <ul>
                {["Flujo completo de tienda", "Modo prueba sin tu cuenta IA", "Paneles Deska estado + licencias"].map(
                  (x) => (
                    <li key={x}>
                      <CheckCircle2 size={16} aria-hidden="true" /> {x}
                    </li>
                  ),
                )}
              </ul>
              <Empezar texto="Probar ahora" />
            </div>
            <div className="oml-price oml-price-soon">
              <Badge variant="secondary">Próximamente</Badge>
              <h3>Créditos por trabajo</h3>
              <p className="oml-price-tag">Tarifas por definir</p>
              <ul>
                {["Límite de tokens visible", "Presupuesto por proyecto", "Sin ciclos infinitos"].map((x) => (
                  <li key={x}>
                    <CheckCircle2 size={16} aria-hidden="true" /> {x}
                  </li>
                ))}
              </ul>
              <Link to="/precio" className={buttonVariants({ variant: "outline", size: "lg", className: "oml-cta" })}>
                Ver detalle <ArrowRight aria-hidden="true" />
              </Link>
            </div>
          </div>
        </section>

        <section className="oml-shell oml-final-wrap">
          <div className="oml-final">
            <div>
              <p className="oml-kicker">05 / Antes del vibe coding</p>
              <h2>
                Don't reinvent.
                <br />
                Assemble.
              </h2>
              <p>No reemplazamos la IA: le damos mejor punto de partida.</p>
              <Empezar texto="Empieza con tu idea" secundario />
            </div>
            <div className="oml-final-aside">
              <ShieldCheck size={25} aria-hidden="true" />
              <h3>Funcional, no solo generado.</h3>
              <p>Licencias y pruebas antes de publicar.</p>
              <a href={RELEASE} target="_blank" rel="noreferrer">
                Lanzamiento <ArrowUpRight size={15} aria-hidden="true" />
              </a>
            </div>
          </div>
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
