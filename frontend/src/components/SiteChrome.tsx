import { useEffect } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { ArrowRight, ArrowUpRight, Download } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { OpenMeldMark } from "@/components/OpenMeldMark";
import "../pages/Landing.css";
import "./SiteChrome.css";

export const GITHUB = "https://github.com/felipevillamil200/openmeld";
export const RELEASES = GITHUB + "/releases/latest";
export const WIKI = GITHUB + "/wiki";
export const RELEASE = GITHUB + "/releases/tag/v0.1.0-alpha";

export function StartLink({ texto = "Abrir sistema", secundario = false }: { texto?: string; secundario?: boolean }) {
  return (
    <Link
      to="/inicio"
      className={buttonVariants({
        size: "lg",
        variant: secundario ? "secondary" : "default",
        className: "oml-cta om-press",
      })}
    >
      {texto}
      <ArrowRight aria-hidden="true" />
    </Link>
  );
}

export function SiteHeader() {
  const { pathname } = useLocation();
  const onLanding = pathname === "/";

  return (
    <header className="oml-header om-site-header">
      <div className="oml-shell oml-nav">
        <Link to="/" className="oml-brand" aria-label="OpenMeld, portada">
          <span className="oml-brand-icon">
            <OpenMeldMark size={18} />
          </span>
          OpenMeld
          <span className="oml-brand-dot">.</span>
        </Link>
        <nav aria-label="Navegación principal" className="om-site-nav">
          <NavLink to="/inicio" className={({ isActive }) => (isActive ? "om-site-active" : "")}>
            Sistema
          </NavLink>
          {onLanding ? (
            <a href="#descargar">Descargar</a>
          ) : (
            <a href={RELEASES} target="_blank" rel="noreferrer">
              <Download size={13} aria-hidden="true" /> .exe
            </a>
          )}
          <a className="om-site-github" href={GITHUB} target="_blank" rel="noreferrer">
            GitHub <ArrowUpRight size={13} aria-hidden="true" />
          </a>
        </nav>
        <StartLink />
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="oml-footer om-site-footer">
      <div className="oml-shell om-footer-grid om-footer-slim">
        <div className="om-footer-brand">
          <Link to="/" className="oml-brand">
            <OpenMeldMark size={18} />
            OpenMeld.
          </Link>
          <p>Don't reinvent. Assemble.</p>
        </div>
        <div className="om-footer-column">
          <strong>Sistema</strong>
          <Link to="/inicio">Abrir</Link>
          <a href={RELEASES} target="_blank" rel="noreferrer">
            Descargar .exe ↗
          </a>
        </div>
        <div className="om-footer-column">
          <strong>Código</strong>
          <a href={GITHUB} target="_blank" rel="noreferrer">
            GitHub ↗
          </a>
          <a href={RELEASE} target="_blank" rel="noreferrer">
            Release ↗
          </a>
        </div>
      </div>
      <div className="oml-shell om-footer-bottom">
        <span>OpenMeld · Deskathon 2026</span>
        <span>Alpha · local-first</span>
      </div>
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
