// Cliente de la API. En desarrollo usa el proxy de Vite; en producción, VITE_API_URL.
export const API = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, "") ?? "";

async function pedir<T>(ruta: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`${API}${ruta}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!r.ok) {
    const cuerpo = await r.json().catch(() => ({}));
    throw new Error(typeof cuerpo.detail === "string" ? cuerpo.detail : `Error ${r.status}`);
  }
  return r.json();
}

export type Evento = {
  tipo_evento: string;
  festejados: string[];
  fecha: string | null;
  hora: string | null;
  lugar: string | null;
  direccion: string | null;
  tema: string;
  colores: string[];
  vestimenta: string | null;
};

export type Invitacion = {
  slug: string;
  evento: Evento;
  textos: { titulo: string; subtitulo: string; mensaje: string; frase_cierre: string; recordatorio: string };
  plantilla: { id: string; nombre: string; colores: string[]; modelo: string };
  modulos: string[];
  creditos: { nombre: string; repo: string; licencia: string }[];
  invitado?: { id: string; nombre: string } | null;
};

export type EventoAgente = {
  t: string;
  agente: string;
  estado: "trabajando" | "listo" | "aviso" | "error";
  mensaje: string;
  datos: Record<string, any> | null;
};

export type Invitado = {
  id: string;
  nombre: string;
  telefono: string | null;
  estado: "pendiente" | "confirmado" | "no_asiste";
  rsvp: { acompanantes: number; restricciones: string | null } | null;
};

export type Panel = {
  titulo: string | null;
  url: string | null;
  invitation: Invitacion | null;
  invitados: Invitado[];
  respuestas_sin_lista: { nombre: string; asistira: boolean; acompanantes: number }[];
  totales: {
    invitados: number;
    pendientes: number;
    confirmados: number;
    no_asisten: number;
    personas: number;
    restricciones: string[];
  };
};

export type Modo = "personal" | "comercial";

export type Pieza = {
  id: string;
  nombre: string;
  repo: string;
  licencia: string;
  estrellas: number | null;
  ultimo_cambio: string | null;
  fuente: "github" | "catalogo";
  que_hace: string;
  recomendada: boolean;
  pedida: boolean;
  veredicto: "aprobada" | "con_aviso" | "excluida";
  razon: string;
};

export type Prueba = { nombre: string; ok: boolean; detalle: string };
export type Uso = { entrada: number; salida: number; llamadas: number; tope: number; agotado: boolean };

export type Proyecto = {
  id: string;
  descripcion: string;
  modo: Modo;
  kit: string | null;
  status: "trabajando" | "esperando_aprobacion" | "listo" | "error";
  url: string | null;
  slug: string | null;
  events: EventoAgente[];
  candidatas: Pieza[];
  verificacion: Prueba[] | null;
  uso: Uso | null;
  entrega: boolean;
};

export type Recordatorio = { guest_id: string; nombre: string; telefono: string | null; mensaje: string; whatsapp: string };

export const api = {
  crearProyecto: (descripcion: string, modo: Modo) =>
    pedir<{ id: string }>("/api/projects", { method: "POST", body: JSON.stringify({ descripcion, modo }) }),
  proyecto: (id: string) => pedir<Proyecto>(`/api/projects/${id}`),
  aprobar: (id: string, repos: string[]) =>
    pedir<{ ok: boolean }>(`/api/projects/${id}/approve`, { method: "POST", body: JSON.stringify({ repos }) }),
  entregaUrl: (id: string) => `${API}/api/projects/${id}/entrega.zip`,
  eventos: (id: string) => new EventSource(`${API}/api/projects/${id}/events`),
  invitacion: (slug: string, g?: string | null) =>
    pedir<Invitacion>(`/api/invitations/${slug}${g ? `?g=${encodeURIComponent(g)}` : ""}`),
  confirmar: (slug: string, datos: object) =>
    pedir<{ ok: boolean; codigo: string; asistira: boolean }>(`/api/invitations/${slug}/rsvp`, {
      method: "POST",
      body: JSON.stringify(datos),
    }),
  panel: (id: string) => pedir<Panel>(`/api/projects/${id}/panel`),
  agregarInvitados: (id: string, invitados: { nombre: string; telefono: string | null }[]) =>
    pedir(`/api/projects/${id}/guests`, { method: "POST", body: JSON.stringify({ invitados }) }),
  editarInvitacion: (id: string, campos: object) =>
    pedir(`/api/projects/${id}/invitation`, { method: "PATCH", body: JSON.stringify(campos) }),
  recordatorios: (id: string) =>
    pedir<{ recordatorios: Recordatorio[]; modo_prueba: boolean }>(`/api/projects/${id}/reminders`, { method: "POST" }),
};

export function fechaLarga(fecha: string | null, hora: string | null): string {
  if (!fecha) return "Fecha por confirmar";
  const d = new Date(`${fecha}T${hora ?? "12:00"}:00`);
  const dia = d.toLocaleDateString("es-MX", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  const texto = hora ? `${dia} · ${hora} h` : dia;
  return texto.charAt(0).toUpperCase() + texto.slice(1);
}
