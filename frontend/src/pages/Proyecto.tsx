import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, type Candidato, type EventoAgente, type Proyecto as P, type Resultado } from "../api";

const AGENTES = [
  { nombre: "Entrevistador", hace: "Entiende tu negocio y escribe los requisitos" },
  { nombre: "Investigador", hace: "Busca proyectos completos en GitHub" },
  { nombre: "Evaluador", hace: "Compara licencia, mantenimiento y riesgos" },
  { nombre: "Tú", hace: "Eliges la base que se adapta" },
  { nombre: "Adaptador", hace: "Modifica una copia del proyecto" },
  { nombre: "Validación", hace: "Instala, construye y revisa con herramientas" },
  { nombre: "Tester", hace: "Interpreta los resultados y propone correcciones" },
];

const TITULOS: Record<string, string> = {
  trabajando: "Los agentes están trabajando",
  entrevista: "Unas preguntas antes de empezar",
  esperando_aprobacion: "Elige la base para tu aplicación",
  listo: "Tu aplicación está lista",
  error: "Algo salió mal",
};

export default function Proyecto() {
  const { id = "" } = useParams();
  const [eventos, setEventos] = useState<EventoAgente[]>([]);
  const [proyecto, setProyecto] = useState<P | null>(null);
  const [ronda, setRonda] = useState(0);

  useEffect(() => {
    const fuente = api.eventos(id);
    const cargar = () => api.proyecto(id).then((p) => { setProyecto(p); setEventos(p.events); });
    setEventos([]);
    fuente.onmessage = (m) => setEventos((prev) => [...prev, JSON.parse(m.data)]);
    fuente.addEventListener("fin", () => { fuente.close(); cargar(); });
    fuente.onerror = () => { fuente.close(); cargar(); };
    return () => fuente.close();
  }, [id, ronda]);

  const seguir = () => { if (proyecto) setProyecto({ ...proyecto, status: "trabajando" }); setRonda((r) => r + 1); };
  const ultimo = (agente: string) => [...eventos].reverse().find((e) => e.agente === agente);
  const error = eventos.find((e) => e.estado === "error");
  const status = !proyecto || proyecto.status === "trabajando" ? (error ? "error" : "trabajando") : proyecto.status;

  return (
    <main className="app">
      <header className="marca"><Link to="/">OpenForge AI</Link></header>
      <h1>{TITULOS[status]}</h1>
      {proyecto?.requisitos && <p className="lead">{proyecto.requisitos.nombre_negocio} · {proyecto.requisitos.tipo}</p>}
      {proyecto?.proveedor_ia && (
        <p className="lead">IA: {proyecto.proveedor_ia}{proyecto.uso?.agotado ? " · tope de tokens: usando respaldo sin IA" : ""}</p>
      )}
      {!proyecto?.proveedor_ia && proyecto?.uso?.agotado && (
        <p className="lead">Tope de tokens: usando respaldo sin IA</p>
      )}

      {proyecto?.status === "entrevista" && <Entrevista proyecto={proyecto} alResponder={seguir} />}
      {proyecto?.status === "esperando_aprobacion" && <Eleccion proyecto={proyecto} alElegir={seguir} />}
      {proyecto?.status === "listo" && <Entrega proyecto={proyecto} />}
      {error && <p className="error tarjeta">{error.mensaje}</p>}

      <h2 className="subtitulo-seccion">Qué hizo cada agente</h2>
      <ol className="agentes">
        {AGENTES.map((a) => {
          const ev = ultimo(a.nombre);
          const estado = ev?.estado === "pregunta" || ev?.estado === "esperando" ? "aviso" : ev?.estado ?? "esperando";
          return (
            <li key={a.nombre} className={`agente ${estado} ${a.nombre === "Tú" ? "humano" : ""}`}>
              <span className="punto" aria-hidden />
              <div>
                <strong>{a.nombre}</strong> <span className="hace">· {a.hace}</span>
                <p>{ev?.mensaje ?? "En espera…"}</p>
              </div>
            </li>
          );
        })}
      </ol>
      {proyecto?.requisitos && <RequisitosVista r={proyecto.requisitos} />}
    </main>
  );
}

function Entrevista({ proyecto, alResponder }: { proyecto: P; alResponder: () => void }) {
  const [resp, setResp] = useState<Record<string, string>>({});
  const [enviando, setEnviando] = useState(false);
  const preguntas = proyecto.preguntas ?? [];
  const listas = preguntas.every((q) => (resp[q.id] ?? "").trim());

  async function enviar(e: React.FormEvent) {
    e.preventDefault();
    setEnviando(true);
    await api.responder(proyecto.id, resp);
    alResponder();
  }

  return (
    <form className="tarjeta" onSubmit={enviar}>
      <h2>El Entrevistador pregunta</h2>
      {preguntas.map((q) => (
        <div className="campo" key={q.id}>
          <label htmlFor={q.id}>{q.pregunta}</label>
          <input id={q.id} placeholder={`Ej.: ${q.ejemplo}`} value={resp[q.id] ?? ""}
            onChange={(e) => setResp({ ...resp, [q.id]: e.target.value })} />
        </div>
      ))}
      <button className="primario" disabled={!listas || enviando}>{enviando ? "Enviando…" : "Buscar proyectos"}</button>
    </form>
  );
}

function Eleccion({ proyecto, alElegir }: { proyecto: P; alElegir: () => void }) {
  const [elegido, setElegido] = useState(proyecto.recomendado ?? "");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState("");

  async function aprobar() {
    setEnviando(true);
    try {
      await api.aprobar(proyecto.id, elegido);
      alElegir();
    } catch (e) {
      setError((e as Error).message);
      setEnviando(false);
    }
  }

  return (
    <section className="tarjeta">
      <h2>Proyectos encontrados en GitHub</h2>
      {proyecto.por_que && <p className="nota"><strong>Evaluador:</strong> {proyecto.por_que}</p>}
      <ul className="candidatas">
        {(proyecto.candidatos ?? []).map((c) => (
          <CandidatoVista key={c.repo} c={c} marcado={elegido === c.repo} alMarcar={() => setElegido(c.repo)} />
        ))}
      </ul>
      <button className="primario" disabled={!elegido || enviando} onClick={aprobar}>
        {enviando ? "Adaptando…" : `Adaptar ${elegido || "…"}`}
      </button>
      <p className="nota">Se descarga una copia del proyecto y se modifica; el original no se toca.</p>
      {error && <p className="error">{error}</p>}
    </section>
  );
}

function CandidatoVista({ c, marcado, alMarcar }: { c: Candidato; marcado: boolean; alMarcar: () => void }) {
  return (
    <li className={`candidata ${marcado ? "marcada" : ""} ${c.excluido ? "excluida" : ""}`}>
      <label>
        <input type="radio" name="base" checked={marcado} disabled={c.excluido} onChange={alMarcar} />
        <div>
          <div className="cabeza">
            <strong>{c.repo}</strong>
            {c.recomendado && <span className="insignia">Recomendado</span>}
            {c.verificada && <span className="insignia suave">Probado antes</span>}
            {!c.excluido && <span className="puntos">{c.puntos}/100</span>}
          </div>
          <p>{c.descripcion || "Sin descripción"}</p>
          <div className="meta">
            <span className="lic">{c.licencia}</span>
            <span className="estrellas">★ {c.estrellas}</span>
            {c.constructor && <span>{c.constructor}</span>}
            <span>último cambio {c.ultimo_cambio}</span>
            <a href={c.url} target="_blank" rel="noreferrer">ver en GitHub</a>
          </div>
          {c.excluido ? (
            <span className="veredicto excluida">No se puede usar: {c.razon_exclusion}</span>
          ) : (
            <ul className="criterios">
              {c.criterios.map((k) => (
                <li key={k.nombre} className={k.ok ? "ok" : "mal"}><span>{k.ok ? "✓" : "!"}</span> {k.nombre}: {k.detalle}</li>
              ))}
            </ul>
          )}
        </div>
      </label>
    </li>
  );
}

const ICONO = { ok: "✓", aviso: "!", fallo: "✗", omitida: "–" };
const VEREDICTO = { funciona: "Funciona", funciona_con_avisos: "Funciona, con avisos", no_funciona: "No funciona todavía" };

function Entrega({ proyecto }: { proyecto: P }) {
  const cambios = [...(proyecto.adaptacion?.cambios ?? []), ...(proyecto.adaptacion?.vista_previa ?? [])];
  return (
    <section className="tarjeta entrega">
      <h2 className={`veredicto-titulo ${proyecto.veredicto}`}>{VEREDICTO[proyecto.veredicto ?? "no_funciona"]}</h2>
      <p>{proyecto.informe?.resumen}</p>
      <div className="acciones">
        {proyecto.vista_previa && (
          <a className="primario" href={api.previaUrl(proyecto.vista_previa)} target="_blank" rel="noreferrer">Abrir vista previa</a>
        )}
        {proyecto.entrega && <a className="secundario" href={api.entregaUrl(proyecto.id)}>Descargar proyecto (.zip)</a>}
        <button className="secundario" disabled title="El conector de Vercel está en camino">Desplegar en Vercel · pronto</button>
      </div>
      {proyecto.vista_previa && (
        <iframe className="previa" src={api.previaUrl(proyecto.vista_previa)} title="Vista previa" />
      )}

      <h3>Informe de validación</h3>
      <p className="nota">Base: {proyecto.base} · Aislamiento: {proyecto.aislamiento}</p>
      <ul className="resultados">
        {(proyecto.validacion ?? []).map((r: Resultado) => (
          <li key={r.id} className={r.estado}>
            <span className="icono">{ICONO[r.estado]}</span>
            <div><strong>{r.nombre}</strong> <small>{r.herramienta}{r.segundos ? ` · ${r.segundos} s` : ""}</small><p>{r.detalle}</p></div>
          </li>
        ))}
      </ul>
      {!!proyecto.informe?.problemas.length && (
        <>
          <h3>Correcciones que propone el Tester</h3>
          <ul className="problemas">
            {proyecto.informe.problemas.map((p, i) => (
              <li key={i} className={p.gravedad}><strong>{p.problema}</strong><p>{p.correccion}</p></li>
            ))}
          </ul>
        </>
      )}

      <h3>Cambios del Adaptador {proyecto.adaptacion?.corregido && <small>(revertidos por el Tester y rehechos por reglas)</small>}</h3>
      <ul className="cambios">
        {cambios.map((c, i) => (
          <li key={i} className={c.aplicado ? "ok" : "mal"}>
            <code>{c.archivo}</code> {c.motivo}{!c.aplicado && <em> — descartado: {c.razon}</em>}
          </li>
        ))}
      </ul>
      <p className="nota">
        IA: {proyecto.uso.llamadas ? `${proyecto.uso.llamadas} llamadas, ${(proyecto.uso.entrada + proyecto.uso.salida).toLocaleString()} de ${proyecto.uso.tope.toLocaleString()} tokens` : "modo de prueba, sin llamadas al modelo"}
      </p>
    </section>
  );
}

function RequisitosVista({ r }: { r: NonNullable<P["requisitos"]> }) {
  return (
    <details className="tarjeta requisitos">
      <summary>Requisitos que escribió el Entrevistador</summary>
      <dl>
        <dt>Productos</dt><dd>{r.productos.join(", ")}</dd>
        <dt>Público</dt><dd>{r.publico}</dd>
        <dt>Colores</dt><dd className="colores">{r.colores.map((c) => <span key={c} style={{ background: c }} title={c} />)}</dd>
        <dt>Funciones</dt><dd>{r.funcionalidades.join(", ")}</dd>
        <dt>Portada</dt><dd>{r.textos.titular_portada} — {r.textos.subtitulo_portada}</dd>
        <dt>Fuera de este MVP</dt><dd>{r.fuera_de_alcance.join(", ") || "—"}</dd>
      </dl>
    </details>
  );
}
