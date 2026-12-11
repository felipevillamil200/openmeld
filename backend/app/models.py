"""Modelos de datos compartidos por la API y los agentes."""
from typing import Literal

from pydantic import BaseModel, Field

class NewProject(BaseModel):
    descripcion: str = Field(min_length=10, max_length=2000)
    modo: Literal["personal", "comercial"] = "comercial"


class Aprobacion(BaseModel):
    """Los repos que el usuario aprueba para armar su producto."""

    repos: list[str] = Field(min_length=1, max_length=20)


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
