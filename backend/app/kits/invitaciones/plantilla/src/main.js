// Invitación armada por OpenMeld. Este archivo es la base; las piezas de código abierto que
// aprobaste se conectan desde ./piezas.js, que el Ensamblador genera solo con esas piezas.
import "./estilo.css";
import inv from "./invitacion.json";
import { API } from "./config.js";
import piezas from "./piezas.js";

const [fondo, acento, texto] = inv.plantilla.colores;
document.documentElement.style.setProperty("--fondo", fondo);
document.documentElement.style.setProperty("--acento", acento);
document.documentElement.style.setProperty("--texto", texto);
document.title = inv.textos.titulo;

const ev = inv.evento;
const app = document.getElementById("app");
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

function fechaLarga() {
  if (!ev.fecha) return "Fecha por confirmar";
  const d = new Date(`${ev.fecha}T${ev.hora ?? "12:00"}:00`);
  const dia = d.toLocaleDateString("es-MX", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  const t = ev.hora ? `${dia} · ${ev.hora} h` : dia;
  return t.charAt(0).toUpperCase() + t.slice(1);
}

const lugar = [ev.lugar, ev.direccion].filter(Boolean).join(", ");
app.innerHTML = `
  <div class="escena" id="escena"><span></span><span></span><span></span><span></span><span></span></div>
  <section class="portada">
    <p class="subtitulo">${esc(inv.textos.subtitulo)}</p>
    <h1>${esc(inv.textos.titulo)}</h1>
    <p class="mensaje">${esc(inv.textos.mensaje)}</p>
    <div class="cuenta" id="cuenta"></div>
    <p class="cuando">${esc(fechaLarga())}</p>
    ${lugar ? `<p>${esc(lugar)} · <a target="_blank" rel="noreferrer" href="https://www.openstreetmap.org/search?query=${encodeURIComponent(lugar)}">Ver mapa</a></p>` : ""}
  </section>
  <section id="secciones"></section>
  <form class="rsvp" id="rsvp">
    <h2>${esc(inv.textos.frase_cierre)}</h2>
    <input name="nombre" placeholder="Tu nombre" required maxlength="80" />
    <div class="opciones">
      <label><input type="radio" name="asistira" value="si" required /> Sí voy</label>
      <label><input type="radio" name="asistira" value="no" /> No podré</label>
    </div>
    <input name="acompanantes" type="number" min="0" max="10" value="0" aria-label="Acompañantes" />
    <input name="restricciones" placeholder="Alergias o restricciones (opcional)" maxlength="200" />
    <button>Enviar</button>
  </form>
  <div class="resultado" id="resultado" hidden></div>
  <footer class="creditos">Hecho con OpenMeld y código abierto:
    ${inv.creditos.map((c) => `<a href="https://github.com/${esc(c.repo)}" target="_blank" rel="noreferrer">${esc(c.repo)}</a> (${esc(c.licencia)})`).join(" · ")}
  </footer>`;

// Cuenta regresiva
const cuenta = document.getElementById("cuenta");
function tic() {
  if (!ev.fecha) return;
  const falta = new Date(`${ev.fecha}T${ev.hora ?? "12:00"}:00`) - Date.now();
  if (falta <= 0) { cuenta.textContent = "¡Es hoy!"; return; }
  const u = [[86400000, "días"], [3600000, "horas"], [60000, "min"], [1000, "seg"]];
  let r = falta;
  cuenta.innerHTML = u.map(([ms, n]) => { const v = Math.floor(r / ms); r -= v * ms; return `<div><b>${v}</b><small>${n}</small></div>`; }).join("");
}
tic(); setInterval(tic, 1000);

// Piezas: cada conector decide dónde se engancha.
const escena = document.getElementById("escena");
const secciones = document.getElementById("secciones");
for (const p of piezas) {
  p.portada?.(escena, inv);
  p.seccion?.(secciones, inv);
}

// Confirmación de asistencia (la guarda la API de OpenMeld)
const guestId = new URLSearchParams(location.search).get("g");
document.getElementById("rsvp").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  const datos = {
    nombre: f.get("nombre"), asistira: f.get("asistira") === "si",
    acompanantes: Number(f.get("acompanantes") || 0),
    restricciones: f.get("restricciones") || null, guest_id: guestId,
  };
  const r = await fetch(`${API}/api/invitations/${inv.slug}/rsvp`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(datos),
  });
  if (!r.ok) { alert("No se pudo enviar. Intenta de nuevo."); return; }
  const resultado = await r.json();
  e.target.hidden = true;
  const caja = document.getElementById("resultado");
  caja.hidden = false;
  caja.innerHTML = `<h2>${resultado.asistira ? "¡Te esperamos!" : "Gracias por avisar"}</h2>`;
  for (const p of piezas) await p.alConfirmar?.(inv, resultado, caja);
});
