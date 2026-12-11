"""Cuerpos de las peticiones a la API."""
from typing import Literal

from pydantic import BaseModel, Field


class NuevoProyecto(BaseModel):
    descripcion: str = Field(min_length=10, max_length=2000)
    modo: Literal["personal", "comercial"] = "comercial"


class Respuestas(BaseModel):
    respuestas: dict[str, str] = Field(max_length=10)


class Eleccion(BaseModel):
    repo: str = Field(pattern=r"^[\w.-]+/[\w.-]+$")


class Despliegue(BaseModel):
    proveedor: Literal["vercel", "render", "netlify"] = "vercel"
