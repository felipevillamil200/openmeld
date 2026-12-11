import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, type Modo } from "../api";

const EJEMPLOS = [
  "Quiero una tienda en línea para mi negocio de artículos deportivos llamado SportZone.",
  "Vendo café de altura de Huehuetenango y quiero una tienda para venderlo en línea.",
  "Tengo una papelería y quiero un catálogo de productos con carrito.",
];

const PASOS = [
  ["Entrevista", "Te pregunta lo que necesita saber"],
  ["Investiga", "Busca proyectos open source completos en GitHub"],
  ["Evalúa", "Compara licencia, mantenimiento y riesgos"],
  ["Tú eliges", "Apruebas la base que se adapta"],
  ["Adapta", "Cambia marca, textos y colores"],
  ["Valida", "Instala, construye y revisa con herramientas reales"],
];

export default function Inicio() {
  const [descripcion, setDescripcion] = useState("");
  const [modo, setModo] = useState<Modo>("comercial");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState("");
  const ir = useNavigate();

  async function empezar(e: React.FormEvent) {
    e.preventDefault();
    setEnviando(true);
    setError("");
    try {
      const { id } = await api.crear(descripcion, modo);
      ir(`/proyecto/${id}`);
    } catch (err) {
      setError((err as Error).message);
      setEnviando(false);
    }
  }

  return (
    <main className="app inicio">
      <header className="marca">OpenForge AI</header>
      <h1>De una idea a una aplicación que funciona.</h1>
      <p className="lead">
        Describe tu negocio. Nuestros agentes encuentran un proyecto open source completo, lo adaptan a ti, lo
        construyen y te muestran qué pruebas pasó.
      </p>

      <form className="tarjeta" onSubmit={empezar}>
        <label htmlFor="desc">¿Qué necesitas?</label>
        <textarea id="desc" rows={4} value={descripcion} onChange={(e) => setDescripcion(e.target.value)}
          placeholder="Ej.: una tienda en línea para mi negocio de…" />
        <div className="ejemplos">
          {EJEMPLOS.map((t) => (
            <button type="button" className="chip" key={t} onClick={() => setDescripcion(t)}>{t.split(" ").slice(0, 6).join(" ")}…</button>
          ))}
        </div>
        <fieldset className="modo">
          <legend>¿Cómo la vas a usar?</legend>
          {(["comercial", "personal"] as Modo[]).map((m) => (
            <label key={m} className={modo === m ? "activo" : ""}>
              <input type="radio" name="modo" checked={modo === m} onChange={() => setModo(m)} />
              <strong>{m === "comercial" ? "Para vender" : "Uso personal"}</strong>
              <small>{m === "comercial" ? "Solo licencias que permiten negocio" : "Acepta más licencias, con aviso"}</small>
            </label>
          ))}
        </fieldset>
        <button className="primario" disabled={descripcion.trim().length < 10 || enviando}>
          {enviando ? "Empezando…" : "Empezar"}
        </button>
        {error && <p className="error">{error}</p>}
      </form>

      <ol className="pasos">
        {PASOS.map(([t, d]) => <li key={t}><strong>{t}</strong><span>{d}</span></li>)}
      </ol>
    </main>
  );
}
