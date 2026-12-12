import { useEffect } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { ArrowRight, ArrowUpRight } from "lucide-react";
import { OpenMeldMark } from "@/components/OpenMeldMark";
import { buttonVariants } from "@/components/ui/button";
import "../pages/Landing.css";
import "./SiteChrome.css";

export const GITHUB = "https://github.com/felipevillamil200/openmeld";
export const WIKI = GITHUB + "/wiki";
export const RELEASE = GITHUB + "/releases/tag/v0.1.0-alpha";

const NAV = [
  { to: "/inicio", text: "Producto" },
  { to: "/nosotros", text: "Nosotros" },
  { to: "/precio", text: "Precios" },
  { to: "/blog", text: "Blog" },
];

export function StartLink({ texto = "Probar OpenMeld", secundario = false }: { texto?: string; secundario?: boolean }) {
  return <Link to="/inicio" className={buttonVariants({ size: "lg", variant: secundario ? "secondary" : "default", className: "oml-cta" })}>{texto}<ArrowRight aria-hidden="true" /></Link>;
}

export function SiteHeader() {
  return (
    <header className="oml-header om-site-header">
      <div className="oml-shell oml-nav">
        <Link to="/" className="oml-brand" aria-label="OpenMeld, portada"><span className="oml-brand-icon"><OpenMeldMark size={18}/></span>OpenMeld<span className="oml-brand-dot">.</span></Link>
        <nav aria-label="Navegación principal" className="om-site-nav">
          {NAV.map(item => <NavLink key={item.to} to={item.to} className={({isActive}) => isActive ? "om-site-active" : ""}>{item.text}</NavLink>)}
          <a className="om-site-github" href={GITHUB} target="_blank" rel="noreferrer">GitHub <ArrowUpRight size={13} aria-hidden="true"/></a>
        </nav>
        <StartLink texto="Empezar"/>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="oml-footer om-site-footer">
      <div className="oml-shell om-footer-grid">
        <div className="om-footer-brand"><Link to="/" className="oml-brand"><OpenMeldMark size={18}/>OpenMeld.</Link><p>Open source. Your ideas. Your future.</p><p>Don't reinvent. Assemble.</p></div>
        <div className="om-footer-column"><strong>Producto</strong><Link to="/inicio">Comenzar</Link><Link to="/precio">Precios</Link><Link to="/faq">Preguntas frecuentes</Link></div>
        <div className="om-footer-column"><strong>OpenMeld</strong><Link to="/nosotros">Nosotros</Link><Link to="/blog">Blog</Link><a href={WIKI} target="_blank" rel="noreferrer">Filosofía ↗</a></div>
        <div className="om-footer-column"><strong>Recursos</strong><a href={GITHUB} target="_blank" rel="noreferrer">GitHub ↗</a><a href={RELEASE} target="_blank" rel="noreferrer">Lanzamiento ↗</a><a href={GITHUB + "/issues"} target="_blank" rel="noreferrer">Comentarios y errores ↗</a></div>
      </div>
      <div className="oml-shell om-footer-bottom"><span>OpenMeld · Deskathon 2026</span><span>Versión alpha en desarrollo</span></div>
    </footer>
  );
}

export function SiteScroll() {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    if (!hash) window.scrollTo(0, 0);
    else requestAnimationFrame(() => document.getElementById(hash.slice(1))?.scrollIntoView());
  }, [pathname, hash]);
  return null;
}
