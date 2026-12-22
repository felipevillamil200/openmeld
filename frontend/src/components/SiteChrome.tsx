import { useEffect, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { ArrowRight, ArrowUpRight, LogOut, Menu, Star } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { API } from "@/api";
import { OpenMeldMark } from "@/components/OpenMeldMark";
import "../pages/Landing.css";
import "./SiteChrome.css";

export const GITHUB = "https://github.com/felipevillamil200/openmeld";
export const RELEASES = GITHUB + "/releases/latest";
export const WIKI = GITHUB + "/wiki";
export const RELEASE = GITHUB + "/releases/tag/v0.1.0-alpha";

export function StartLink({ texto = "Comenzar", secundario = false }: { texto?: string; secundario?: boolean }) {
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

export function GitHubStarLink() {
  return (
    <a className="om-github-star" href={GITHUB} target="_blank" rel="noreferrer" title="Abrir OpenMeld en GitHub">
      <Star aria-hidden="true" />
      <span>Apóyanos con una estrella</span>
    </a>
  );
}

export function GitHubSessionBadge() {
  const [githubUser, setGithubUser] = useState<{login?: string; avatar_url?: string} | null>(null);
  const [cerrandoSesion, setCerrandoSesion] = useState(false);
  const [errorSesion, setErrorSesion] = useState("");

  useEffect(() => {
    let vigente = true;
    let revision = 0;
    let reintento: number | undefined;
    const cargar = () => {
      window.clearTimeout(reintento);
      const turno = ++revision;
      fetch(`${API}/api/auth/github/me`, { credentials: "include", cache: "no-store" })
        .then((r) => {
          if (!r.ok) throw new Error("No se pudo comprobar la sesión");
          return r.json();
        })
        .then((data) => { if (vigente && turno === revision) setGithubUser(data?.autenticado ? data : null); })
        .catch(() => { if (vigente && turno === revision) reintento = window.setTimeout(cargar, 2500); });
    };
    cargar();
    window.addEventListener("openmeld:github-auth", cargar);
    window.addEventListener("focus", cargar);
    return () => {
      vigente = false;
      window.clearTimeout(reintento);
      window.removeEventListener("openmeld:github-auth", cargar);
      window.removeEventListener("focus", cargar);
    };
  }, []);

  async function cerrarSesion() {
    setCerrandoSesion(true);
    setErrorSesion("");
    try {
      const r = await fetch(`${API}/api/auth/github/logout`, { method: "POST", credentials: "include" });
      if (!r.ok) throw new Error("No se pudo cerrar sesión");
      setGithubUser(null);
      window.dispatchEvent(new Event("openmeld:github-auth"));
    } catch {
      setErrorSesion("No se pudo cerrar sesión. Reintenta.");
    } finally {
      setCerrandoSesion(false);
    }
  }

  if (!githubUser) return null;
  return (
    <div className="om-site-account" title="Sesión de GitHub activa">
      {githubUser.avatar_url && <img src={githubUser.avatar_url} alt="" aria-hidden="true" />}
      <span>{githubUser.login}</span>
      <button type="button" disabled={cerrandoSesion} onClick={() => void cerrarSesion()} aria-label="Cerrar sesión de GitHub" title={errorSesion || "Cerrar sesión"}>

        <LogOut aria-hidden="true" />
      </button>
      {errorSesion && <span role="alert" className="sr-only">{errorSesion}</span>}
    </div>
  );
}

export function SiteHeader() {
  const { pathname } = useLocation();

  const onLanding = pathname === "/";
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    if (!onLanding) return;
    const onScroll = () => {
      // Stay dark-glass while over photo hero; flip to light pill in Codex stage+
      const hero = document.querySelector(".oml-hero") as HTMLElement | null;
      const threshold = hero ? Math.max(120, hero.offsetHeight - 72) : window.innerHeight * 0.72;
      setScrolled(window.scrollY > threshold);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll, { passive: true });
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  }, [onLanding]);

  return (
    <header
      className={[
        "om-site-header",
        onLanding ? "om-site-header--float" : "",
        onLanding && scrolled ? "is-scrolled" : "",
      ]
        .filter(Boolean)
        .join(" ")}
    >
      <div className="oml-shell oml-nav om-site-pill">
        <Link to="/" className="oml-brand" aria-label="OpenMeld, portada">
          <span className="oml-brand-icon">
            <OpenMeldMark size={16} />
          </span>
          OpenMeld
          <span className="oml-brand-dot">.</span>
        </Link>
        <nav aria-label="Navegación principal" className="om-site-nav">
          <Link to="/#sistema">Cómo funciona</Link>
          <NavLink to="/nosotros" className={({ isActive }) => (isActive ? "om-site-active" : "")}>Nosotros</NavLink>
          <NavLink to="/blog" className={({ isActive }) => (isActive ? "om-site-active" : "")}>Blog</NavLink>
          <NavLink to="/documentacion" className={({ isActive }) => (isActive ? "om-site-active" : "")}>Documentación</NavLink>
        </nav>
        <details key={pathname} className="om-site-mobile-menu">
          <summary aria-label="Abrir menú"><Menu size={20} aria-hidden="true"/></summary>
          <nav aria-label="Navegación móvil" onClick={e => e.currentTarget.closest("details")?.removeAttribute("open")}>
            <Link to="/#sistema">Cómo funciona</Link><Link to="/nosotros">Nosotros</Link><Link to="/blog">Blog</Link><Link to="/documentacion">Documentación</Link><Link to="/descargar">Escritorio</Link>
          </nav>
        </details>
        <div className="om-site-actions">
          <GitHubStarLink />
          <GitHubSessionBadge />
          <StartLink />
        </div>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="oml-footer om-site-footer">
      <div className="oml-shell om-footer-grid">
        <div className="om-footer-brand">
          <Link to="/" className="oml-brand">
            <OpenMeldMark size={18} />
            OpenMeld.
          </Link>
          <p>No reinventes. Ensambla.</p>
        </div>
        <div className="om-footer-column">
          <strong>Sistema</strong>
          <Link to="/inicio">Crear mi proyecto</Link><Link to="/#sistema">Cómo funciona</Link>
          <Link to="/documentacion">Documentación</Link>
          <Link to="/descargar">Escritorio</Link>
        </div>
        <div className="om-footer-column">
          <strong>Conócenos</strong><Link to="/nosotros">Nosotros</Link><Link to="/blog">Blog</Link><Link to="/faq">Preguntas frecuentes</Link></div><div className="om-footer-column"><strong>Proyecto abierto</strong>
          <a href={GITHUB} target="_blank" rel="noreferrer">
            GitHub ↗
          </a>
          <a href={WIKI} target="_blank" rel="noreferrer">Wiki ↗</a><a href={RELEASE} target="_blank" rel="noreferrer">
            Versión alpha ↗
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
  const { pathname, hash, key } = useLocation();
  useEffect(() => {
    if (!hash) window.scrollTo({top:0,left:0,behavior:"instant"});
    else requestAnimationFrame(() => document.getElementById(hash.slice(1))?.scrollIntoView());
  }, [pathname, hash, key]);
  return null;
}
