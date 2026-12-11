"""AI Provider Manager: conecta proveedores de IA y elige cuál usa cada agente.

- Cada tarea (entrevista, investigación, evaluación, adaptación, pruebas) puede ir a un proveedor
  distinto: OPENFORGE_IA_<TAREA>=claude|openai|gemini (por defecto OPENFORGE_IA, y si no, claude).
- Presupuesto de tokens por proyecto (OPENFORGE_TOKENS_POR_PROYECTO) y por llamada. Al llegar al
  tope, el agente usa su respaldo sin modelo y el flujo sigue.
- Sin proveedor conectado (o con OPENFORGE_MOCK=1) todo corre en modo de prueba: respaldos
  deterministas, sin gastar.

Las credenciales viven solo en variables de entorno del backend: nunca se envían a los modelos ni a
la web.
"""
import contextvars
import os
from contextlib import contextmanager
from typing import TypeVar

from pydantic import BaseModel

from . import claude

T = TypeVar("T", bound=BaseModel)

TOPE_POR_PROYECTO = int(os.getenv("OPENFORGE_TOKENS_POR_PROYECTO", "80000"))
TOPE_POR_LLAMADA = int(os.getenv("OPENFORGE_TOKENS_POR_LLAMADA", "8000"))
TAREAS = ("entrevista", "investigacion", "evaluacion", "adaptacion", "pruebas")


class Pendiente:
    """Proveedor contemplado cuyo conector todavía no está escrito."""

    def __init__(self, id: str, nombre: str, variable: str):
        self.ID, self.NOMBRE, self.MODELO, self._variable = id, nombre, None, variable

    def conectado(self) -> bool:
        return bool(os.getenv(self._variable))

    async def estructurado(self, *_a, **_k):
        raise RuntimeError(f"el conector de {self.NOMBRE} todavía no está implementado")


PROVEEDORES = {
    "claude": claude,
    "openai": Pendiente("openai", "OpenAI", "OPENAI_API_KEY"),
    "gemini": Pendiente("gemini", "Gemini (Google)", "GEMINI_API_KEY"),
}

_uso: contextvars.ContextVar[dict | None] = contextvars.ContextVar("openforge_uso", default=None)


class IANoDisponible(Exception):
    """No hubo respuesta utilizable del modelo: el agente debe usar su respaldo."""


def proveedor_para(tarea: str) -> str:
    return os.getenv(f"OPENFORGE_IA_{tarea.upper()}") or os.getenv("OPENFORGE_IA") or "claude"


def mock_mode() -> bool:
    return os.getenv("OPENFORGE_MOCK") == "1" or not any(p.conectado() for p in PROVEEDORES.values())


def estado() -> dict:
    return {
        "modo_prueba": mock_mode(),
        "proveedores": [{"id": k, "nombre": p.NOMBRE, "conectado": p.conectado(), "modelo": p.MODELO,
                         "implementado": not isinstance(p, Pendiente)} for k, p in PROVEEDORES.items()],
        "tareas": {t: proveedor_para(t) for t in TAREAS},
        "tope_tokens_por_proyecto": TOPE_POR_PROYECTO,
    }


def uso_nuevo() -> dict:
    return {"entrada": 0, "salida": 0, "llamadas": 0, "tope": TOPE_POR_PROYECTO, "agotado": False}


@contextmanager
def presupuesto(uso: dict):
    """Todas las llamadas dentro del bloque cuentan contra `uso` (se modifica en sitio)."""
    token = _uso.set(uso)
    try:
        yield uso
    finally:
        _uso.reset(token)


async def estructurado(tarea: str, system: str, prompt: str, schema: type[T],
                       max_tokens: int = TOPE_POR_LLAMADA) -> T:
    if mock_mode():
        raise IANoDisponible("modo de prueba")
    proveedor = PROVEEDORES.get(proveedor_para(tarea))
    if proveedor is None or not proveedor.conectado():
        raise IANoDisponible(f"el proveedor para «{tarea}» no está conectado")
    max_tokens = min(max_tokens, TOPE_POR_LLAMADA)
    uso = _uso.get()
    if uso is not None and uso["entrada"] + uso["salida"] + max_tokens > uso["tope"]:
        uso["agotado"] = True
        raise IANoDisponible("se alcanzó el tope de tokens del proyecto")
    try:
        obj, entrada, salida = await proveedor.estructurado(system, prompt, schema, max_tokens)
    except RuntimeError as exc:
        raise IANoDisponible(str(exc)) from exc
    if uso is not None:
        uso["entrada"] += entrada
        uso["salida"] += salida
        uso["llamadas"] += 1
    return obj
