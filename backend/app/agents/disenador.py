"""Agente Diseñador: escribe los textos de la invitación con el tono del evento."""
from ..models import EventSpec, InvitationTexts
from . import llm

SYSTEM = (
    "Eres el Diseñador de OpenMeld. Escribes los textos de una invitación digital en español de "
    "México, cálidos y breves, con el tono del evento. No inventes datos que no estén en el JSON "
    "(fechas, lugares, nombres). En el recordatorio usa literalmente {nombre} y {enlace}."
)


async def run(spec: EventSpec) -> tuple[InvitationTexts, bool]:
    try:
        textos = await llm.structured(SYSTEM, spec.model_dump_json(), InvitationTexts, max_tokens=2000)
        if "{enlace}" not in textos.recordatorio:
            textos.recordatorio += " Confirma aquí: {enlace}"
        return textos, True
    except llm.LLMUnavailable:
        return _respaldo(spec), False


def _respaldo(spec: EventSpec) -> InvitationTexts:
    quien = " y ".join(spec.festejados) or "nuestra celebración"
    titulos = {
        "xv": (f"Mis XV años · {quien}", "Una noche para recordar"),
        "boda": (f"{quien}", "Nos casamos"),
        "bautizo": (f"Bautizo de {quien}", "Acompáñanos en este día especial"),
        "cumpleanos": (f"Cumpleaños de {quien}", "¡Vamos a celebrar!"),
    }
    titulo, subtitulo = titulos.get(spec.tipo_evento, (quien, "Estás invitado"))
    return InvitationTexts(
        titulo=titulo,
        subtitulo=subtitulo,
        mensaje="Nos encantaría que nos acompañes. Tu presencia hará este día todavía más especial.",
        frase_cierre="Por favor confirma tu asistencia",
        recordatorio="¡Hola {nombre}! Te esperamos. ¿Nos confirmas si puedes venir? Aquí está la invitación: {enlace}",
    )
