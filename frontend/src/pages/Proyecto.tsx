import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, type EventoAgente } from "../api";

const AGENTES = [
  { nombre: "Intérprete", hace: "Entiende tu descripción" },
  { nombre: "Buscador", hace: "Elige piezas de código abierto en GitHub" },
  { nombre: "Revisor", hace: "Revisa que las licencias permitan usarlas" },
  { nombre: "Diseñador", hace: "Escribe los textos y elige colores" },
  { nombre: "Publicador", hace: "Publica tu invitación" },
  { nombre: "Verificador", hace: "Comprueba que funciona" },
];

export default function Proyecto() {
  const { id = "" } = useParams();
  const [eventos, setEventos] = useState<EventoAgente[]>([]);
  const [fin, setFin] = useState<{ status: string; url: string | null } | null>(null);

  useEffect(() => {
    setEventos([]);
    setFin(null);
    const fuente = api.eventos(id);
    fuente.onmessage = (m) => setEventos((prev) => [...prev, JSON.parse(m.data)]);
    fuente.addEventListener("fin", (m) => {
      setFin(JSON.parse((m as MessageEvent).data));
      fuente.close();
    });
    fuente.onerror = () => {
      // Si se corta la conexión, consulta el estado final una vez.
      fuente.close();
      api.proyecto(id).then((p) => {
        setEventos(p.events);
        if (p.status !== "trabajando") setFin({ status: p.status, url: p.url });
      });
    };
    return () => fuente.close();
  }, [id]);

  const ultimo = (agente: string) => [...eventos].reverse().find((e) => e.agente === agente);
  const error = eventos.find((e) => e.estado === "error");
  const slug = fin?.url?.split("/i/")[1];

  return (
    <main className="app">
      <header className="marca"><Link to="/">OpenMeld</Link></header>
      <h1>{fin?.status === "listo" ? "¡Tu invitación está lista!" : "Los agentes están trabajando"}</h1>

      <ol className="agentes">
        {AGENTES.map((a) => {
          const ev = ultimo(a.nombre);
          const estado = ev?.estado ?? "esperando";
          return (
            <li key={a.nombre} className={`agente ${estado}`}>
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

      {fin?.status === "listo" && slug && (
        <div className="acciones">
          <Link className="primario" to={`/i/${slug}`}>Ver invitación</Link>
          <Link className="secundario" to={`/panel/${id}`}>Abrir mi panel</Link>
          <p className="nota">Guarda el enlace del panel: es tu llave para ver confirmaciones.</p>
        </div>
      )}
    </main>
  );
}

function Detalle({ ev }: { ev?: EventoAgente }) {
  if (!ev?.datos) return null;
  const piezas = ev.datos.piezas as Record<string, any>[] | undefined;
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
  const avisos = (ev.datos.avisos ?? []) as string[];
  return avisos.length ? <ul className="avisos">{avisos.map((a) => <li key={a}>{a}</li>)}</ul> : null;
}
