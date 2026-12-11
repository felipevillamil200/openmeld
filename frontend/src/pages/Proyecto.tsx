import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, type EventoAgente, type Pieza, type Proyecto as P, type Prueba } from "../api";

const AGENTES = [
  { nombre: "Intérprete", hace: "Entiende lo que pides y elige el kit" },
  { nombre: "Buscador", hace: "Busca piezas de código abierto en GitHub" },
  { nombre: "Revisor", hace: "Revisa que las licencias permitan usarlas" },
  { nombre: "Tú", hace: "Apruebas qué piezas usar" },
  { nombre: "Diseñador", hace: "Escribe los textos y elige colores" },
  { nombre: "Ensamblador", hace: "Une las piezas aprobadas en tu proyecto" },
  { nombre: "Publicador", hace: "Lo publica en internet" },
  { nombre: "Verificador", hace: "Comprueba que funciona y que solo usa lo aprobado" },
];

const TITULOS: Record<string, string> = {
  trabajando: "Los agentes están trabajando",
  esperando_aprobacion: "Elige qué piezas usar",
  listo: "¡Tu proyecto está listo!",
  error: "Algo salió mal",
};

export default function Proyecto() {
  const { id = "" } = useParams();
  const [eventos, setEventos] = useState<EventoAgente[]>([]);
  const [proyecto, setProyecto] = useState<P | null>(null);
  const [ronda, setRonda] = useState(0); // se reabre el flujo en vivo al aprobar

  useEffect(() => {
    setEventos([]);
    const fuente = api.eventos(id);
    const cargar = () => api.proyecto(id).then((p) => { setProyecto(p); setEventos(p.events); });
    fuente.onmessage = (m) => setEventos((prev) => [...prev, JSON.parse(m.data)]);
    fuente.addEventListener("fin", () => { fuente.close(); cargar(); });
    fuente.onerror = () => { fuente.close(); cargar(); };
    return () => fuente.close();
  }, [id, ronda]);

  const ultimo = (agente: string) => [...eventos].reverse().find((e) => e.agente === agente);
  const error = eventos.find((e) => e.estado === "error");
  const status = proyecto?.status === "trabajando" || !proyecto ? (error ? "error" : "trabajando") : proyecto.status;

  return (
    <main className="app">
      <header className="marca"><Link to="/">OpenMeld</Link></header>
      <h1>{TITULOS[status]}</h1>

      <ol className="agentes">
        {AGENTES.map((a) => {
          const ev = ultimo(a.nombre);
          const estado = ev?.estado ?? "esperando";
          return (
            <li key={a.nombre} className={`agente ${estado} ${a.nombre === "Tú" ? "humano" : ""}`}>
              <span className="punto" aria-hidden />
              <div>
                <strong>{a.nombre}</strong> <span className="hace">· {a.hace}</span>
                <p>{ev?.mensaje ?? "En espera…"}</p>
                {ev?.estado !== "trabajando" && <Detalle ev={ev} />}
              </div>
            </li>
          );
        })}
      </ol>

      {error && <p className="error">{error.mensaje}</p>}

      {proyecto?.status === "esperando_aprobacion" && (
        <Aprobacion proyecto={proyecto} alAprobar={() => { setProyecto({ ...proyecto, status: "trabajando" }); setRonda((r) => r + 1); }} />
      )}

      {proyecto?.status === "listo" && <Entrega proyecto={proyecto} />}
    </main>
  );
}

function Aprobacion({ proyecto, alAprobar }: { proyecto: P; alAprobar: () => void }) {
  const usables = proyecto.candidatas.filter((c) => c.veredicto !== "excluida");
  const [elegidas, setElegidas] = useState<Set<string>>(
    () => new Set(usables.filter((c) => c.recomendada || c.pedida).map((c) => c.repo)),
  );
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function alternar(repo: string) {
    setElegidas((prev) => {
      const s = new Set(prev);
      if (s.has(repo)) s.delete(repo); else s.add(repo);
      return s;
    });
  }

  async function aprobar() {
    setEnviando(true);
    setError(null);
    try {
      await api.aprobar(proyecto.id, [...elegidas]);
      alAprobar();
    } catch (e) {
      setError((e as Error).message);
      setEnviando(false);
    }
  }

  return (
    <section className="tarjeta aprobacion">
      <h2>Las piezas que encontraron los agentes</h2>
      <p className="nota">
        Uso <b>{proyecto.modo}</b>. Marca las que quieres en tu proyecto; las que el Revisor excluyó no se
        pueden elegir. Solo lo que apruebes entra al código.
      </p>
      <ul className="candidatas">
        {proyecto.candidatas.map((c) => (
          <Candidata key={c.repo} c={c} marcada={elegidas.has(c.repo)} alternar={() => alternar(c.repo)} />
        ))}
      </ul>
      {error && <p className="error">{error}</p>}
      <button className="primario" onClick={aprobar} disabled={enviando || elegidas.size === 0}>
        {enviando ? "Armando…" : `Aprobar y armar (${elegidas.size})`}
      </button>
    </section>
  );
}

function Candidata({ c, marcada, alternar }: { c: Pieza; marcada: boolean; alternar: () => void }) {
  const bloqueada = c.veredicto === "excluida";
  return (
    <li className={`candidata ${c.veredicto} ${marcada ? "marcada" : ""}`}>
      <label>
        <input type="checkbox" checked={marcada} disabled={bloqueada} onChange={alternar} />
        <div>
          <strong>{c.nombre}</strong>
          <p>{c.que_hace}</p>
          <p className="meta">
            <a href={`https://github.com/${c.repo}`} target="_blank" rel="noreferrer">{c.repo}</a>
            <span className="lic">{c.licencia}</span>
            {c.estrellas != null && <span className="estrellas">★ {c.estrellas.toLocaleString("es-MX")}</span>}
            {c.ultimo_cambio && <span>actualizado {c.ultimo_cambio}</span>}
            {c.fuente === "catalogo" && <span>(dato guardado, GitHub no respondió)</span>}
          </p>
          <small className={`veredicto ${c.veredicto}`}>
            {bloqueada ? "Excluida: " : c.veredicto === "con_aviso" ? "Con aviso: " : "Aprobada: "}
            {c.razon}
          </small>
        </div>
      </label>
    </li>
  );
}

function Entrega({ proyecto }: { proyecto: P }) {
  const ruta = proyecto.url ? new URL(proyecto.url).pathname : null;
  const uso = proyecto.uso;
  return (
    <section className="tarjeta entrega">
      <h2>Entrega</h2>
      <div className="acciones">
        {ruta && <Link className="primario" to={ruta}>Ver resultado</Link>}
        <Link className="secundario" to={`/panel/${proyecto.id}`}>Abrir mi panel</Link>
        {proyecto.entrega && <a className="secundario" href={api.entregaUrl(proyecto.id)}>Descargar proyecto (.zip)</a>}
      </div>
      <p className="nota">
        Guarda el enlace del panel: es tu llave. El .zip trae el código armado, las licencias completas y
        cómo publicarlo en tu propio hosting.
      </p>
      {proyecto.verificacion && <Pruebas pruebas={proyecto.verificacion} />}
      {uso && (
        <p className="nota">
          {uso.llamadas === 0
            ? "Modo de prueba: sin llamadas al modelo."
            : `Modelo: ${uso.llamadas} llamadas, ${(uso.entrada + uso.salida).toLocaleString("es-MX")} tokens de un tope de ${uso.tope.toLocaleString("es-MX")}.`}
          {uso.agotado && " Se alcanzó el tope; los agentes usaron sus respaldos."}
        </p>
      )}
    </section>
  );
}

function Pruebas({ pruebas }: { pruebas: Prueba[] }) {
  return (
    <ul className="pruebas">
      {pruebas.map((p) => (
        <li key={p.nombre} className={p.ok ? "ok" : "mal"}>
          <span aria-hidden>{p.ok ? "✓" : "✗"}</span> <b>{p.nombre}</b> <small>{p.detalle}</small>
        </li>
      ))}
    </ul>
  );
}

function Detalle({ ev }: { ev?: EventoAgente }) {
  if (!ev?.datos) return null;
  const piezas = ev.datos.piezas as Pieza[] | undefined;
  if (piezas?.length) {
    return (
      <ul className="piezas">
        {piezas.map((p) => (
          <li key={p.repo} className={p.veredicto ?? ""}>
            <a href={`https://github.com/${p.repo}`} target="_blank" rel="noreferrer">{p.repo}</a>{" "}
            <span className="lic">{p.licencia}</span>
            {p.estrellas != null && <span className="estrellas">★ {p.estrellas.toLocaleString("es-MX")}</span>}
            {p.razon && <small>{p.razon}</small>}
          </li>
        ))}
      </ul>
    );
  }
  const archivos = ev.datos.archivos as string[] | undefined;
  if (archivos?.length) {
    return (
      <details className="archivos">
        <summary>{archivos.length} archivos</summary>
        <ul>{archivos.map((a) => <li key={a}><code>{a}</code></li>)}</ul>
      </details>
    );
  }
  const avisos = (ev.datos.avisos ?? []) as string[];
  return avisos.length ? <ul className="avisos">{avisos.map((a) => <li key={a}>{a}</li>)}</ul> : null;
}
