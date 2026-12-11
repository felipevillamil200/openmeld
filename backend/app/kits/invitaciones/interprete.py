"""Agente Intérprete: convierte la descripción libre en datos estructurados del evento."""
import re
from datetime import date

from .modelos import EventSpec
from ...motor import llm

SYSTEM = (
    "Eres el Intérprete de OpenMeld. Lees la descripción de un evento escrita por una persona "
    "y extraes los datos para su invitación. No inventes datos: si algo no se menciona, déjalo "
    "en null (o lista vacía). Las fechas van en AAAA-MM-DD; si no dan año, usa la próxima vez "
    "que caiga esa fecha a partir de hoy ({hoy}). Las horas en HH:MM de 24 horas."
)


async def run(descripcion: str) -> tuple[EventSpec, bool]:
    """Devuelve (spec, usó_modelo)."""
    try:
        spec = await llm.structured(SYSTEM.format(hoy=date.today().isoformat()), descripcion, EventSpec)
        return spec, True
    except llm.LLMUnavailable:
        return _respaldo(descripcion), False


# --- Respaldo sin modelo: reglas simples, suficientes para probar el flujo ---------------------

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
COLORES = ["azul marino", "azul", "dorado", "plateado", "blanco", "negro", "rosa", "rojo", "verde",
           "morado", "lila", "amarillo", "naranja", "beige", "turquesa", "vino"]
NO_NOMBRES = {"Salón", "Salon", "Jardín", "Jardin", "Hacienda", "Iglesia", "Parroquia", "Quiero",
              "Tema", "Colores", "Guadalajara", "Monterrey", "México", "Mexico", "Ciudad"}


def _tipo(t: str) -> str:
    if re.search(r"\bxv\b|quince", t):
        return "xv"
    if "boda" in t:
        return "boda"
    if "bautizo" in t:
        return "bautizo"
    if "cumple" in t:
        return "cumpleanos"
    return "otro"


def _fecha(t: str) -> str | None:
    m = re.search(r"(\d{1,2}) de (" + "|".join(MESES) + r")(?: de (\d{4}))?", t)
    if not m:
        return None
    dia, mes = int(m.group(1)), MESES.index(m.group(2)) + 1
    hoy = date.today()
    anio = int(m.group(3)) if m.group(3) else hoy.year
    try:
        f = date(anio, mes, dia)
        if not m.group(3) and f < hoy:
            f = date(anio + 1, mes, dia)
        return f.isoformat()
    except ValueError:
        return None


def _hora(t: str) -> str | None:
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.|hrs|h\b)", t)
    if not m:
        return None
    h, mins = int(m.group(1)), int(m.group(2) or 0)
    if m.group(3).startswith("p") and h < 12:
        h += 12
    return f"{h:02d}:{mins:02d}" if h < 24 else None


def _respaldo(descripcion: str) -> EventSpec:
    t = descripcion.lower()
    nombre = r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+"
    nombres: list[str] = []
    for m in re.finditer(
        r"(?:de mi (?:hermana|hermano|hija|hijo|sobrina|sobrino|prima|primo|nieta|nieto|esposa|esposo) "
        rf"|\bde |\bpara )({nombre}(?: y {nombre})?)", descripcion):
        candidatos = [n for n in m.group(1).split(" y ") if n not in NO_NOMBRES and n.lower() not in MESES]
        if candidatos:
            nombres = candidatos
            break
    lugar = re.search(
        r"en (?:el |la )?((?:sal[oó]n|jard[ií]n|hacienda|iglesia|parroquia|terraza|casa|quinta)[^,.\n]*)",
        descripcion, re.IGNORECASE)
    ciudad = re.search(r"en (?:el |la )?(?:sal[oó]n|jard[ií]n|hacienda|iglesia|parroquia|terraza|casa|quinta)"
                       r"[^,.\n]*,\s*([^,.\n]+)", descripcion, re.IGNORECASE)
    tema = re.search(r"tema:?\s*([^,.\n]+)", descripcion, re.IGNORECASE)
    tipo = _tipo(t)
    return EventSpec(
        tipo_evento=tipo,
        festejados=nombres,
        anfitrion=None,
        fecha=_fecha(t),
        hora=_hora(t),
        lugar=lugar.group(1).strip() if lugar else None,
        direccion=ciudad.group(1).strip() if ciudad else None,
        tema=tema.group(1).strip() if tema else {"xv": "noche de estrellas", "boda": "jardín floral",
                                                   "cumpleanos": "fiesta de colores"}.get(tipo, "clásica"),
        colores=[c for c in COLORES if c in t and not (c == "azul" and "azul marino" in t)],
        vestimenta=None,
        pide_fotos=bool(re.search(r"fotos?|álbum|album|galer", t)),
    )
