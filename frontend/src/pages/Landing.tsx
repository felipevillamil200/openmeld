import { Link } from "react-router-dom";
import { ArrowRight, ArrowUpRight, Blocks, Code2, GitBranch, Search, ShieldCheck, PackageCheck, Compass, CheckCircle2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { buttonVariants } from "@/components/ui/button";
import "./Landing.css";
import { SiteHeader, SiteFooter } from "@/components/SiteChrome";

const GITHUB = "https://github.com/felipevillamil200/openmeld";
const WIKI = GITHUB + "/wiki";
const RELEASE = GITHUB + "/releases/tag/v0.1.0-alpha";

const pasos = [
  { nombre: "Descubre", texto: "Encuentra proyectos de código abierto que ya resuelven parte de tu idea.", icono: Search },
  { nombre: "Selecciona", texto: "Compara alternativas, licencias, ventajas y limitaciones. Tú eliges la base.", icono: Compass },
  { nombre: "Ensambla", texto: "Los agentes adaptan y conectan el software seleccionado a tus necesidades.", icono: Blocks },
  { nombre: "Valida y decide", texto: "Revisa las pruebas, conoce los pendientes y decide si continuar desarrollando.", icono: ShieldCheck },
];

function Empezar({ texto = "Probar OpenMeld", secundario = false }: { texto?: string; secundario?: boolean }) {
  return <Link to="/inicio" className={buttonVariants({ size: "lg", variant: secundario ? "secondary" : "default", className: "oml-cta" })}>{texto}<ArrowRight aria-hidden="true" /></Link>;
}

function VisualProceso() {
  return (
    <div className="oml-visual" aria-label="Ilustración conceptual: del código abierto a una base funcional">
      <div className="oml-visual-top"><span className="oml-window-dots" aria-hidden="true"><i/><i/><i/></span><span>OpenMeld / flujo conceptual</span></div>
      <div className="oml-visual-body">
        <div className="oml-visual-caption"><span>01 / DESCUBRIR</span><GitBranch size={15} aria-hidden="true"/></div>
        <div className="oml-sources">
          {["Proyecto base", "Componentes", "Documentación"].map((item, i) => <div key={item} className="oml-source"><Code2 size={19} aria-hidden="true"/><span>{item}</span><small>0{i+1}</small></div>)}
        </div>
        <div className="oml-connect" aria-hidden="true"><svg viewBox="0 0 300 42" preserveAspectRatio="none"><path d="M50 0 V14 Q50 20 60 20 H140 Q150 20 150 30 V42 M150 0 V42 M250 0 V14 Q250 20 240 20 H160 Q150 20 150 30" fill="none" stroke="currentColor" strokeWidth="1.3"/></svg></div>
        <div className="oml-engine"><span className="oml-engine-icon"><Blocks size={24} aria-hidden="true"/></span><div><strong>OpenMeld</strong><small>Evaluar · adaptar · comprobar</small></div><ArrowRight size={18} aria-hidden="true"/></div>
        <div className="oml-down" aria-hidden="true"/>
        <div className="oml-output">
          <div className="oml-output-head"><PackageCheck size={23} aria-hidden="true"/><div><strong>Tu propia base</strong><small>Resultado que puedes revisar</small></div></div>
          <div className="oml-output-items">{["Código y licencias", "Pruebas y pendientes", "Ruta de desarrollo"].map(item => <span key={item}><CheckCircle2 size={14} aria-hidden="true"/>{item}</span>)}</div>
        </div>
      </div>
      <div className="oml-visual-foot">De una idea a un producto propio. Sin empezar desde cero.</div>
    </div>
  );
}

export default function Landing() {
  return (
    <div className="oml">
      <SiteHeader/>
      <main>
        <section className="oml-hero oml-shell" aria-labelledby="oml-title">
          <div className="oml-hero-copy">
            <a href={RELEASE} className="oml-release" target="_blank" rel="noreferrer"><Badge variant="outline">v0.1.0-alpha</Badge><span>Una nueva forma de crear software</span><ArrowUpRight size={14} aria-hidden="true"/></a>
            <h1 id="oml-title">El mundo ya escribió el código.<br/><span>Ahora crea lo tuyo.</span></h1>
            <p className="oml-lead">Antes de gastar tiempo, dinero y tokens programando con IA, descubre cuánto de tu idea ya existe.</p>
            <p className="oml-description">OpenMeld conecta proyectos de código abierto con tus ideas. Nuestros agentes buscan, evalúan y adaptan software para que puedas construir sobre una base real, sin empezar desde cero.</p>
            <div className="oml-actions"><Empezar/><a href="#como-funciona" className="oml-text-action">Descubre cómo funciona <ArrowRight size={16} aria-hidden="true"/></a></div>
            <p className="oml-note">Primera versión del Deskathon · Tiendas en línea para pequeños negocios.</p>
          </div>
          <VisualProceso/>
        </section>
        <section className="oml-strip" aria-label="Principios de OpenMeld">
          <div className="oml-shell oml-strip-inner"><span>Descubre antes de generar.</span><span>Reutiliza antes de reinventar.</span><span>Valida antes de entregar.</span></div>
        </section>
        <section id="por-que" className="oml-shell oml-section oml-why">
          <div><p className="oml-kicker">01 / El problema</p><h2>El código existe.<br/>El acceso sigue siendo el problema.</h2></div>
          <div className="oml-why-copy"><p>La IA nos permite construir software más rápido. Pero también podemos pasar horas generando código, corrigiendo errores y consumiendo tokens para resolver problemas que otros desarrolladores ya solucionaron.</p><p>El código abierto contiene soluciones valiosas, aunque no siempre sean fáciles de encontrar, instalar o combinar. OpenMeld busca cerrar esa distancia.</p><strong>Programa lo que realmente necesitas, no lo que ya existe.</strong><a href={WIKI} target="_blank" rel="noreferrer" className="oml-text-action">Conoce nuestra filosofía <ArrowUpRight size={15} aria-hidden="true"/></a></div>
        </section>
        <section id="como-funciona" className="oml-process">
          <div className="oml-shell oml-section">
            <p className="oml-kicker">02 / Cómo funciona</p><h2>Tu idea. El trabajo de los agentes.</h2>
            <p className="oml-section-lead">Tú tomas las decisiones. Los agentes se encargan del trabajo técnico.</p>
            <ol className="oml-steps">
              {pasos.map(({ nombre, texto, icono: Icono }, i) => <li key={nombre}><Card className="oml-step"><div className="oml-step-top"><Icono size={23} aria-hidden="true"/><span>0{i+1}</span></div><h3>{nombre}</h3><p>{texto}</p></Card></li>)}
            </ol>
          </div>
        </section>
        <section className="oml-shell oml-section">
          <p className="oml-kicker">03 / Tu idea, tus posibilidades</p><h2>Construye para ti. O construye un negocio.</h2>
          <div className="oml-use-grid">
            <Card className="oml-use"><span className="oml-use-label">Uso personal</span><h3>Haz tuya la tecnología.</h3><p>Adapta herramientas a tus necesidades, automatiza tareas y reduce tu dependencia de aplicaciones de terceros.</p></Card>
            <Card className="oml-use"><span className="oml-use-label">Uso comercial</span><h3>Dale vida a tu marca.</h3><p>Construye la base de un producto o servicio propio, conociendo los permisos y obligaciones de sus licencias.</p></Card>
          </div>
          <p className="oml-note">Nuestra visión es universal. El MVP inicial se centra en tiendas en línea; otros casos forman parte de la visión futura.</p>
        </section>
        <section className="oml-shell oml-final-wrap">
          <div className="oml-final">
            <div><p className="oml-kicker">04 / Antes del vibe coding</p><h2>Don't reinvent.<br/>Assemble.</h2><p>No reemplazamos la programación con IA: le damos un mejor punto de partida. Descubre, valida y decide si la base te sirve o si necesitas seguir construyendo.</p><Empezar texto="Empieza con tu idea" secundario/></div>
            <div className="oml-final-aside"><ShieldCheck size={25} aria-hidden="true"/><h3>Funcional, no solamente generado.</h3><p>Una base funcional no equivale a un producto listo para producción. Revisa seguridad, licencias y requisitos comerciales antes de publicarlo.</p><a href={RELEASE} target="_blank" rel="noreferrer">Lee nuestro lanzamiento <ArrowUpRight size={15} aria-hidden="true"/></a></div>
          </div>
        </section>
      </main>
      <SiteFooter/>
    </div>
  );
}
