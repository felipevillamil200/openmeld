import { useEffect, useRef, useState } from "react";
import { useParams, useSearchParams } from "react-router-dom";
import { api, fechaLarga, type Invitacion as Inv } from "../api";

export default function Invitacion() {
  const { slug = "" } = useParams();
  const [params] = useSearchParams();
  const g = params.get("g");
  const [inv, setInv] = useState<Inv | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.invitacion(slug, g).then(setInv).catch((e) => setError(e.message));
  }, [slug, g]);

  if (error) return <main className="app"><p className="error">{error}</p></main>;
  if (!inv) return <main className="app"><p>Cargando invitación…</p></main>;

  const [fondo, acento, texto] = inv.plantilla.colores;
  const ev = inv.evento;
  const lugar = [ev.lugar, ev.direccion].filter(Boolean).join(", ");

  return (
    <div className="invitacion" style={{ "--fondo": fondo, "--acento": acento, "--texto": texto } as React.CSSProperties}>
      <Escena modelo={inv.plantilla.modelo} plantilla={inv.plantilla.id} con3d={inv.modulos.includes("modelo_3d")} />
      <section className="contenido">
        {inv.invitado && <p className="saludo">Hola, {inv.invitado.nombre} 👋</p>}
        <p className="subtitulo">{inv.textos.subtitulo}</p>
        <h1>{inv.textos.titulo}</h1>
        <p className="mensaje">{inv.textos.mensaje}</p>

        <CuentaRegresiva fecha={ev.fecha} hora={ev.hora} />

        <div className="datos">
          <p className="cuando">{fechaLarga(ev.fecha, ev.hora)}</p>
          {lugar && (
            <p>
              {lugar} ·{" "}
              <a href={`https://www.openstreetmap.org/search?query=${encodeURIComponent(lugar)}`} target="_blank" rel="noreferrer">
                Ver mapa
              </a>
            </p>
          )}
          {ev.vestimenta && <p>Vestimenta: {ev.vestimenta}</p>}
          {ev.fecha && <button className="enlace" onClick={() => descargarIcs(inv, lugar)}>Agregar a mi calendario</button>}
        </div>

        {inv.modulos.includes("album_fotos") && (
          <div className="album">
            <h2>Álbum del evento</h2>
            <p>Pronto compartiremos el enlace para que subas tus fotos.</p>
          </div>
        )}

        <Confirmar inv={inv} />

        <footer className="creditos">
          Hecho con OpenMeld y piezas de código abierto:{" "}
          {inv.creditos.map((c, i) => (
            <span key={c.repo}>
              {i > 0 && " · "}
              <a href={`https://github.com/${c.repo}`} target="_blank" rel="noreferrer">{c.repo}</a> ({c.licencia})
            </span>
          ))}
        </footer>
      </section>
    </div>
  );
}

// Solo se descarga el código de las piezas que el usuario aprobó (import dinámico).
function Escena({ modelo, plantilla, con3d }: { modelo: string; plantilla: string; con3d: boolean }) {
  const ref = useRef<HTMLElement>(null);
  const [falla, setFalla] = useState(false);

  const [existe, setExiste] = useState(false);

  useEffect(() => {
    // Solo se monta el visor si el .glb existe; si no, fondo animado en lugar de una caja vacía.
    setExiste(false);
    setFalla(false);
    fetch(modelo, { method: "HEAD" })
      .then((r) => {
        const tipo = r.headers.get("content-type") ?? "";
        if (con3d && r.ok && !tipo.includes("text/html")) import("@google/model-viewer").then(() => setExiste(true));
        else setFalla(true);
      })
      .catch(() => setFalla(true));
  }, [modelo, con3d]);

  useEffect(() => {
    const el = ref.current;
    const alFallar = () => setFalla(true);
    el?.addEventListener("error", alFallar);
    return () => el?.removeEventListener("error", alFallar);
  }, [existe]);

  if (falla || !existe) return <div className={`escena respaldo ${plantilla}`} aria-hidden><span /><span /><span /><span /><span /></div>;
  return (
    <div className="escena">
      <model-viewer ref={ref} src={modelo} alt="Decoración 3D de la invitación" autoplay auto-rotate camera-controls disable-zoom shadow-intensity="1" />
    </div>
  );
}

function CuentaRegresiva({ fecha, hora }: { fecha: string | null; hora: string | null }) {
  const [ahora, setAhora] = useState(Date.now());
  useEffect(() => {
    const t = setInterval(() => setAhora(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);
  if (!fecha) return null;
  const falta = new Date(`${fecha}T${hora ?? "12:00"}:00`).getTime() - ahora;
  if (falta <= 0) return <p className="cuenta">¡Es hoy!</p>;
  const partes: [number, string][] = [
    [Math.floor(falta / 86400000), "días"],
    [Math.floor((falta / 3600000) % 24), "horas"],
    [Math.floor((falta / 60000) % 60), "min"],
    [Math.floor((falta / 1000) % 60), "seg"],
  ];
  return (
    <div className="cuenta">
      {partes.map(([n, u]) => <div key={u}><b>{n}</b><span>{u}</span></div>)}
    </div>
  );
}

function Confirmar({ inv }: { inv: Inv }) {
  const [nombre, setNombre] = useState(inv.invitado?.nombre ?? "");
  const [asistira, setAsistira] = useState<boolean | null>(null);
  const [acompanantes, setAcompanantes] = useState(0);
  const [restricciones, setRestricciones] = useState("");
  const [resultado, setResultado] = useState<{ codigo: string; asistira: boolean; qr?: string } | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function enviar(e: React.FormEvent) {
    e.preventDefault();
    if (asistira === null) return;
    setError(null);
    try {
      const r = await api.confirmar(inv.slug, {
        nombre, asistira, acompanantes: asistira ? acompanantes : 0,
        restricciones: restricciones || null, guest_id: inv.invitado?.id ?? null,
      });
      let qr: string | undefined;
      if (r.asistira && inv.modulos.includes("pase_qr")) {
        const { default: QRCode } = await import("qrcode");
        qr = await QRCode.toDataURL(`OPENMELD|${inv.slug}|${r.codigo}`, { margin: 1, width: 220 });
      }
      if (r.asistira && inv.modulos.includes("confeti")) {
        const { default: confetti } = await import("canvas-confetti");
        confetti({ particleCount: 140, spread: 80, origin: { y: 0.7 }, colors: inv.plantilla.colores });
      }
      setResultado({ ...r, qr });
    } catch (err) {
      setError((err as Error).message);
    }
  }

  if (resultado) {
    return (
      <div className="confirmado">
        {resultado.asistira ? (
          <>
            <h2>¡Te esperamos!</h2>
            {resultado.qr && <img src={resultado.qr} alt={`Pase QR ${resultado.codigo}`} width={180} height={180} />}
            {resultado.qr ? <p>Tu pase: <b>{resultado.codigo}</b>. Muéstralo en la entrada.</p>
              : <p>Tu código de confirmación: <b>{resultado.codigo}</b>.</p>}
          </>
        ) : (
          <h2>Gracias por avisarnos. ¡Te extrañaremos!</h2>
        )}
      </div>
    );
  }

  return (
    <form className="rsvp" onSubmit={enviar}>
      <h2>{inv.textos.frase_cierre}</h2>
      <input value={nombre} onChange={(e) => setNombre(e.target.value)} placeholder="Tu nombre" required maxLength={80} />
      <div className="opciones">
        <button type="button" className={asistira === true ? "activo" : ""} onClick={() => setAsistira(true)}>Sí voy</button>
        <button type="button" className={asistira === false ? "activo" : ""} onClick={() => setAsistira(false)}>No podré</button>
      </div>
      {asistira && (
        <>
          <label>
            ¿Cuántos te acompañan?
            <input type="number" min={0} max={10} value={acompanantes} onChange={(e) => setAcompanantes(Number(e.target.value))} />
          </label>
          <input value={restricciones} onChange={(e) => setRestricciones(e.target.value)} placeholder="Alergias o dieta (opcional)" maxLength={200} />
        </>
      )}
      {error && <p className="error">{error}</p>}
      <button className="primario" disabled={asistira === null || !nombre.trim()}>Enviar</button>
    </form>
  );
}

function descargarIcs(inv: Inv, lugar: string) {
  const { fecha, hora } = inv.evento;
  const inicio = new Date(`${fecha}T${hora ?? "12:00"}:00`);
  const fin = new Date(inicio.getTime() + 5 * 3600000);
  const f = (d: Date) => d.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
  const ics = [
    "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//OpenMeld//ES", "BEGIN:VEVENT",
    `UID:${inv.slug}@openmeld`, `DTSTAMP:${f(new Date())}`, `DTSTART:${f(inicio)}`, `DTEND:${f(fin)}`,
    `SUMMARY:${inv.textos.titulo}`, `LOCATION:${lugar}`, `DESCRIPTION:${location.href}`,
    "END:VEVENT", "END:VCALENDAR",
  ].join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar" }));
  a.download = `${inv.slug}.ics`;
  a.click();
}
