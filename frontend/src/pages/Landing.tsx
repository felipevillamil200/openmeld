import { Link } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  Blocks,
  Code2,
  GitBranch,
  Search,
  ShieldCheck,
  PackageCheck,
  Compass,
  CheckCircle2,
  Store,
  Truck,
  UserRound,
  Sparkles,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { buttonVariants } from "@/components/ui/button";
import "./Landing.css";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";

const GITHUB = "https://github.com/felipevillamil200/openmeld";
const WIKI = GITHUB + "/wiki";
const RELEASE = GITHUB + "/releases/tag/v0.1.0-alpha";

const pasos = [
  { nombre: "Cuentas", texto: "Describes el negocio en una frase. Preguntas cortas si hace falta.", icono: Sparkles },
  { nombre: "Busca", texto: "Los agentes rastrean repos open source reales y los comparan.", icono: Search },
  { nombre: "Eliges", texto: "Ves opciones, licencias y riesgos. Tú decides la base.", icono: Compass },
  { nombre: "Prueba", texto: "Adaptamos marca y textos, validamos que abra y te dejamos el zip.", icono: ShieldCheck },
];

const casos = [
  {
    titulo: "SportZone · calzado",
    texto: "Catálogo, carrito y marca propia sobre una base ya escrita.",
    img: "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1200&q=80",
    alt: "Zapatillas deportivas sobre fondo de color",
  },
  {
    titulo: "Tienda de barrio",
    texto: "Productos locales sin montar el stack desde cero.",
    img: "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=1200&q=80",
    alt: "Interior de tienda de ropa",
  },
  {
    titulo: "Entregas y logística",
    texto: "Cuando el negocio necesita mover pedidos, partimos de software que ya existe.",
    img: "https://images.unsplash.com/photo-1566576721346-d4a3b4eaeb55?auto=format&fit=crop&w=1200&q=80",
    alt: "Camión de entrega en la calle",
  },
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

function VisualProceso() {
  return (
    <div className="oml-visual oml-reveal" aria-label="Ilustración: del código abierto a una base funcional">
      <div className="oml-visual-top">
        <span className="oml-window-dots" aria-hidden="true">
          <i />
          <i />
          <i />
        </span>
        <span>OpenMeld / flujo</span>
      </div>
      <div className="oml-visual-body">
        <div className="oml-visual-caption">
          <span>01 / DESCUBRIR</span>
          <GitBranch size={15} aria-hidden="true" />
        </div>
        <div className="oml-sources">
          {["Proyecto base", "Componentes", "Docs"].map((item, i) => (
            <div key={item} className="oml-source">
              <Code2 size={19} aria-hidden="true" />
              <span>{item}</span>
              <small>0{i + 1}</small>
            </div>
          ))}
        </div>
        <div className="oml-connect" aria-hidden="true">
          <svg viewBox="0 0 300 42" preserveAspectRatio="none">
            <path
              d="M50 0 V14 Q50 20 60 20 H140 Q150 20 150 30 V42 M150 0 V42 M250 0 V14 Q250 20 240 20 H160 Q150 20 150 30"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.3"
            />
          </svg>
        </div>
        <div className="oml-engine">
          <span className="oml-engine-icon">
            <Blocks size={24} aria-hidden="true" />
          </span>
          <div>
            <strong>OpenMeld</strong>
            <small>Evaluar · adaptar · comprobar</small>
          </div>
          <ArrowRight size={18} aria-hidden="true" />
        </div>
        <div className="oml-down" aria-hidden="true" />
        <div className="oml-output">
          <div className="oml-output-head">
            <PackageCheck size={23} aria-hidden="true" />
            <div>
              <strong>Tu propia base</strong>
              <small>Lista para revisar</small>
            </div>
          </div>
          <div className="oml-output-items">
            {["Código y licencias", "Pruebas y pendientes", "Ruta de desarrollo"].map((item) => (
              <span key={item}>
                <CheckCircle2 size={14} aria-hidden="true" />
                {item}
              </span>
            ))}
          </div>
        </div>
      </div>
      <div className="oml-visual-foot">De una idea a un producto propio. Sin empezar desde cero.</div>
    </div>
  );
}

export default function Landing() {
  return (
    <div className="oml">
      <SiteHeader />
      <main>
        <section className="oml-hero oml-shell" aria-labelledby="oml-title">
          <div className="oml-hero-copy oml-reveal">
            <a href={RELEASE} className="oml-release" target="_blank" rel="noreferrer">
              <Badge variant="outline">v0.1.0-alpha</Badge>
              <span>Deskathon 2026 · alpha</span>
              <ArrowUpRight size={14} aria-hidden="true" />
            </a>
            <h1 id="oml-title">
              El mundo ya escribió el código.
              <br />
              <span>Ahora crea lo tuyo.</span>
            </h1>
            <p className="oml-lead">
              Antes de gastar tiempo y tokens, descubre cuánto de tu idea ya existe en open source.
            </p>
            <p className="oml-description">
              OpenMeld busca, evalúa y adapta software real a tu negocio. Tú decides. Los agentes hacen el trabajo
              técnico.
            </p>
            <div className="oml-actions">
              <Empezar />
              <a href="#que-hace" className="oml-text-action">
                ¿Qué resuelve? <ArrowRight size={16} aria-hidden="true" />
              </a>
            </div>
            <p className="oml-note">MVP: tiendas en línea para pequeños negocios. Visión más amplia en camino.</p>
          </div>
          <VisualProceso />
        </section>

        <section className="oml-strip" aria-label="Principios">
          <div className="oml-shell oml-strip-inner">
            <span>Descubre antes de generar.</span>
            <span>Reutiliza antes de reinventar.</span>
            <span>Valida antes de entregar.</span>
          </div>
        </section>

        <section id="que-hace" className="oml-shell oml-section oml-reveal">
          <p className="oml-kicker">01 / Qué hace</p>
          <h2>Un programa que arma tu tienda sobre código que ya existe.</h2>
          <p className="oml-section-lead">
            No es un chat vacío. Es un flujo: entrevista → búsqueda en GitHub → elección de base → adaptación →
            pruebas → zip o vista previa.
          </p>
          <div className="oml-feat-grid">
            {[
              {
                icon: Store,
                t: "Para el negocio",
                d: "SportZone, café, papelería: describes qué vendes y a quién. Sale una base usable.",
              },
              {
                icon: Search,
                t: "Busca de verdad",
                d: "Agentes miran repos, estrellas, licencias y riesgos. Ves candidatos, no magia.",
              },
              {
                icon: ShieldCheck,
                t: "Prueba y entrega",
                d: "Validación automática, informe claro y descarga cuando pasa.",
              },
            ].map(({ icon: Icon, t, d }) => (
              <Card key={t} className="oml-feat">
                <Icon size={22} aria-hidden="true" />
                <h3>{t}</h3>
                <p>{d}</p>
              </Card>
            ))}
          </div>
        </section>

        <section id="como-funciona" className="oml-process">
          <div className="oml-shell oml-section">
            <p className="oml-kicker">02 / Cómo funciona</p>
            <h2>Tu idea. El trabajo de los agentes.</h2>
            <p className="oml-section-lead">Tú tomas las decisiones. Ellos buscan, adaptan y comprueban.</p>
            <ol className="oml-steps">
              {pasos.map(({ nombre, texto, icono: Icono }, i) => (
                <li key={nombre}>
                  <Card className="oml-step oml-reveal">
                    <div className="oml-step-top">
                      <Icono size={23} aria-hidden="true" />
                      <span>0{i + 1}</span>
                    </div>
                    <h3>{nombre}</h3>
                    <p>{texto}</p>
                  </Card>
                </li>
              ))}
            </ol>
          </div>
        </section>

        <section className="oml-shell oml-section" aria-labelledby="casos-title">
          <p className="oml-kicker">03 / Casos reales</p>
          <h2 id="casos-title">De zapatos a entregas. Misma idea.</h2>
          <p className="oml-section-lead">Fotos de comercio real — no renders genéricos.</p>
          <div className="oml-cases">
            {casos.map((c) => (
              <article key={c.titulo} className="oml-case oml-reveal">
                <img src={c.img} alt={c.alt} loading="lazy" decoding="async" />
                <div>
                  <h3>{c.titulo}</h3>
                  <p>{c.texto}</p>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="oml-shell oml-section oml-why">
          <div>
            <p className="oml-kicker">04 / Impacto</p>
            <h2>
              Menos tokens tirados.
              <br />
              Más producto propio.
            </h2>
          </div>
          <div className="oml-why-copy">
            <p>
              Generar todo con IA gasta tiempo y dinero en piezas que ya existen. OpenMeld empieza por el open source:
              licencia clara, base comprobable, tú eliges.
            </p>
            <p>
              <strong>Personal:</strong> herramientas a tu medida.
              <br />
              <strong>Comercial:</strong> marca y tienda con reglas de licencia a la vista.
            </p>
            <div className="oml-impact-row">
              <span>
                <UserRound size={16} aria-hidden="true" /> Uso personal
              </span>
              <span>
                <Store size={16} aria-hidden="true" /> Uso comercial
              </span>
              <span>
                <Truck size={16} aria-hidden="true" /> Más verticales próximamente
              </span>
            </div>
            <a href={WIKI} target="_blank" rel="noreferrer" className="oml-text-action">
              Filosofía <ArrowUpRight size={15} aria-hidden="true" />
            </a>
          </div>
        </section>

        <section id="precios" className="oml-shell oml-section">
          <p className="oml-kicker">05 / Precios</p>
          <h2>Alpha ahora. Planes claros después.</h2>
          <div className="oml-price-row">
            <Card className="oml-price">
              <Badge variant="outline">Ahora</Badge>
              <h3>Prototipo Deskathon</h3>
              <p className="oml-price-tag">Gratis en demo</p>
              <ul>
                {["Flujo completo de tienda", "Modo prueba sin tu cuenta IA", "Paneles Deska de estado y licencias"].map(
                  (x) => (
                    <li key={x}>
                      <CheckCircle2 size={16} aria-hidden="true" /> {x}
                    </li>
                  ),
                )}
              </ul>
              <Empezar texto="Probar ahora" />
            </Card>
            <Card className="oml-price oml-price-soon">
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
            </Card>
          </div>
        </section>

        <section className="oml-shell oml-final-wrap">
          <div className="oml-final">
            <div>
              <p className="oml-kicker">06 / Antes del vibe coding</p>
              <h2>
                Don't reinvent.
                <br />
                Assemble.
              </h2>
              <p>
                No reemplazamos la IA: le damos mejor punto de partida. Descubre, valida y decide.
              </p>
              <Empezar texto="Empieza con tu idea" secundario />
            </div>
            <div className="oml-final-aside">
              <ShieldCheck size={25} aria-hidden="true" />
              <h3>Funcional, no solo generado.</h3>
              <p>Revisa seguridad y licencias antes de publicar.</p>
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
