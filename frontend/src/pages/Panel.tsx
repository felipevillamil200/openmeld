import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, fechaLarga, type Panel as P, type Recordatorio } from "../api";

const ETIQUETA = { pendiente: "Pendiente", confirmado: "Confirmado", no_asiste: "No asiste" };

export default function Panel() {
  const { id = "" } = useParams();
  const [panel, setPanel] = useState<P | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [lista, setLista] = useState("");
  const [recordatorios, setRecordatorios] = useState<Recordatorio[] | null>(null);
  const [persiguiendo, setPersiguiendo] = useState(false);

  const cargar = useCallback(() => api.panel(id).then(setPanel).catch((e) => setError(e.message)), [id]);
  useEffect(() => {
    cargar();
    const t = setInterval(cargar, 5000); // las confirmaciones aparecen solas
    return () => clearInterval(t);
  }, [cargar]);

  async function agregar(e: React.FormEvent) {
    e.preventDefault();
    const invitados = lista
      .split("\n")
      .map((l) => l.trim())
      .filter(Boolean)
      .map((l) => {
        const [nombre, telefono] = l.split(",").map((x) => x.trim());
        return { nombre, telefono: telefono || null };
      });
    if (!invitados.length) return;
    await api.agregarInvitados(id, invitados);
    setLista("");
    cargar();
  }

  async function perseguir() {
    setPersiguiendo(true);
    try {
      setRecordatorios((await api.recordatorios(id)).recordatorios);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setPersiguiendo(false);
    }
  }

  if (error) return <main className="app"><p className="error">{error}</p></main>;
  if (!panel) return <main className="app"><p>Cargando panel…</p></main>;
  const t = panel.totales;
  const ev = panel.invitation?.evento;

  return (
    <main className="app panel">
      <header className="marca"><Link to="/">OpenMeld</Link></header>
      <h1>{panel.titulo ?? "Mi evento"}</h1>
      {ev && <p className="lead">{fechaLarga(ev.fecha, ev.hora)}{ev.lugar ? ` · ${ev.lugar}` : ""}</p>}
      {panel.url && (
        <p className="compartir">
          <a href={panel.url} target="_blank" rel="noreferrer">{panel.url}</a>{" "}
          <button className="enlace" onClick={() => navigator.clipboard.writeText(panel.url!)}>Copiar</button>
        </p>
      )}

      <div className="totales">
        <div><b>{t.personas}</b><span>personas confirmadas</span></div>
        <div><b>{t.confirmados}</b><span>respuestas «sí»</span></div>
        <div><b>{t.pendientes}</b><span>pendientes</span></div>
        <div><b>{t.no_asisten}</b><span>no asisten</span></div>
      </div>
      {t.restricciones.length > 0 && (
        <p className="nota">Para la cocina: {t.restricciones.join(" · ")}</p>
      )}

      {ev && (!ev.fecha || !ev.hora || !ev.lugar) && <Completar id={id} ev={ev} alGuardar={cargar} />}

      <section className="tarjeta">
        <h2>Invitados</h2>
        {panel.invitados.length === 0 ? (
          <p className="nota">Agrega tu lista para que los agentes sepan a quién perseguir.</p>
        ) : (
          <table>
            <tbody>
              {panel.invitados.map((g) => (
                <tr key={g.id}>
                  <td>{g.nombre}</td>
                  <td className="tel">{g.telefono ?? "—"}</td>
                  <td><span className={`estado ${g.estado}`}>{ETIQUETA[g.estado]}</span></td>
                  <td>{g.rsvp && g.estado === "confirmado" ? `+${g.rsvp.acompanantes}` : ""}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {panel.respuestas_sin_lista.length > 0 && (
          <p className="nota">
            También respondieron sin estar en la lista: {panel.respuestas_sin_lista.map((r) => `${r.nombre} (${r.asistira ? "sí" : "no"})`).join(", ")}
          </p>
        )}
        <form onSubmit={agregar}>
          <textarea value={lista} onChange={(e) => setLista(e.target.value)} rows={4}
            placeholder={"Un invitado por línea: Nombre, teléfono\nTía Rosa, 33 1234 5678"} />
          <button className="secundario">Agregar invitados</button>
        </form>
      </section>

      <section className="tarjeta">
        <h2>Perseguir pendientes</h2>
        <p className="nota">El agente escribe un recordatorio para cada invitado que no ha respondido. Toca para enviarlo por WhatsApp.</p>
        <button className="primario" onClick={perseguir} disabled={persiguiendo || t.pendientes === 0}>
          {persiguiendo ? "Escribiendo recordatorios…" : `Preparar ${t.pendientes} recordatorios`}
        </button>
        {recordatorios && (
          <ul className="recordatorios">
            {recordatorios.map((r) => (
              <li key={r.guest_id}>
                <div><strong>{r.nombre}</strong><p>{r.mensaje}</p></div>
                <a className="whatsapp" href={r.whatsapp} target="_blank" rel="noreferrer">Enviar</a>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}

function Completar({ id, ev, alGuardar }: { id: string; ev: NonNullable<P["invitation"]>["evento"]; alGuardar: () => void }) {
  const [fecha, setFecha] = useState(ev.fecha ?? "");
  const [hora, setHora] = useState(ev.hora ?? "");
  const [lugar, setLugar] = useState(ev.lugar ?? "");
  async function guardar(e: React.FormEvent) {
    e.preventDefault();
    await api.editarInvitacion(id, { fecha: fecha || null, hora: hora || null, lugar: lugar || null });
    alGuardar();
  }
  return (
    <form className="tarjeta aviso" onSubmit={guardar}>
      <h2>Faltan datos de tu invitación</h2>
      <div className="fila">
        <input type="date" value={fecha} onChange={(e) => setFecha(e.target.value)} />
        <input type="time" value={hora} onChange={(e) => setHora(e.target.value)} />
        <input value={lugar} onChange={(e) => setLugar(e.target.value)} placeholder="Lugar" />
      </div>
      <button className="secundario">Guardar</button>
    </form>
  );
}
