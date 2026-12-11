"""Modelos de datos compartidos por la API y los agentes."""
from typing import Literal

from pydantic import BaseModel, Field

TipoEvento = Literal["boda", "xv", "bautizo", "cumpleanos", "otro"]


class EventSpec(BaseModel):
    """Lo que el Intérprete entiende de la descripción del usuario."""

    tipo_evento: TipoEvento
    festejados: list[str] = Field(description="Nombre(s) de quien se celebra")
    anfitrion: str | None = Field(description="Quien organiza, si se menciona")
    fecha: str | None = Field(description="Fecha en formato AAAA-MM-DD, si se menciona")
    hora: str | None = Field(description="Hora en formato HH:MM de 24 h, si se menciona")
    lugar: str | None = Field(description="Nombre del salón, jardín o lugar")
    direccion: str | None = Field(description="Dirección o ciudad del lugar")
    tema: str = Field(description="Tema o estilo visual en pocas palabras")
    colores: list[str] = Field(description="Colores mencionados, en español")
    vestimenta: str | None = Field(description="Código de vestimenta, si se menciona")
    pide_fotos: bool = Field(description="True si pide álbum o galería de fotos")


class InvitationTexts(BaseModel):
    """Lo que escribe el Diseñador."""

    titulo: str = Field(description="Título principal, máximo 6 palabras")
    subtitulo: str = Field(description="Una línea que acompaña al título")
    mensaje: str = Field(description="Mensaje cálido de invitación, 2 o 3 frases")
    frase_cierre: str = Field(description="Frase corta de cierre, junto al botón de confirmar")
    recordatorio: str = Field(
        description="Plantilla de recordatorio por WhatsApp; usa {nombre} y {enlace} tal cual"
    )


class Reminder(BaseModel):
    guest_id: str
    mensaje: str


class Reminders(BaseModel):
    """Lo que escribe el Perseguidor: un mensaje por invitado pendiente."""

    recordatorios: list[Reminder]


class NewProject(BaseModel):
    descripcion: str = Field(min_length=10, max_length=2000)


class GuestIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=80)
    telefono: str | None = Field(default=None, max_length=20)


class GuestsIn(BaseModel):
    invitados: list[GuestIn] = Field(max_length=500)


class RsvpIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=80)
    asistira: bool
    acompanantes: int = Field(default=0, ge=0, le=10)
    restricciones: str | None = Field(default=None, max_length=200)
    guest_id: str | None = None
