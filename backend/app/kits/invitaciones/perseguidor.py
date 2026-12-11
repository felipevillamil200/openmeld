"""Agente Perseguidor: prepara recordatorios personalizados para quien no ha confirmado.

No envía nada por su cuenta: devuelve enlaces wa.me listos para que el anfitrión los toque.
(La API oficial de WhatsApp requiere aprobación de Meta; queda para después de la demo.)
"""
import json
import re
from urllib.parse import quote

from .modelos import Reminders
from ...motor import llm

SYSTEM = (
    "Eres el Perseguidor de OpenMeld. Escribes recordatorios de WhatsApp para invitados que no han "
    "confirmado su asistencia. Uno por invitado, cálido y breve (máximo 2 frases), en español de "
    "México, variando un poco la redacción. Incluye literalmente {enlace} donde va el enlace. "
    "Devuelve el mismo guest_id que recibiste."
)


TITULOS = {"don", "doña", "tía", "tío", "tia", "tio", "sr.", "sra.", "abuela", "abuelo", "prima", "primo"}


def primer_nombre(nombre: str) -> str:
    partes = nombre.split()
    if len(partes) > 1 and partes[0].lower() in TITULOS:
        return " ".join(partes[:2])
    return partes[0] if partes else nombre


def _wa_link(telefono: str | None, mensaje: str) -> str:
    digitos = re.sub(r"\D", "", telefono or "")
    if len(digitos) == 10:  # número mexicano sin lada internacional
        digitos = "52" + digitos
    base = f"https://wa.me/{digitos}" if digitos else "https://wa.me/"
    return f"{base}?text={quote(mensaje)}"


async def run(project: dict, pendientes: list[dict], enlace: str) -> tuple[list[dict], bool]:
    plantilla = project["invitation"]["textos"]["recordatorio"]
    mensajes: dict[str, str] = {}
    uso_modelo = False
    if pendientes:
        contexto = {
            "evento": project["invitation"]["textos"]["titulo"],
            "fecha": project["invitation"]["evento"].get("fecha"),
            "invitados": [{"guest_id": g["id"], "nombre": g["nombre"]} for g in pendientes],
        }
        try:
            res = await llm.structured(SYSTEM, json.dumps(contexto, ensure_ascii=False), Reminders)
            mensajes = {r.guest_id: r.mensaje for r in res.recordatorios}
            uso_modelo = True
        except llm.LLMUnavailable:
            pass

    salida = []
    for g in pendientes:
        texto = mensajes.get(g["id"]) or plantilla
        texto = texto.replace("{nombre}", primer_nombre(g["nombre"]))
        enlace_personal = f"{enlace}?g={g['id']}"
        texto = texto.replace("{enlace}", enlace_personal) if "{enlace}" in texto else f"{texto} {enlace_personal}"
        salida.append({"guest_id": g["id"], "nombre": g["nombre"], "telefono": g.get("telefono"),
                       "mensaje": texto, "whatsapp": _wa_link(g.get("telefono"), texto)})
    return salida, uso_modelo
