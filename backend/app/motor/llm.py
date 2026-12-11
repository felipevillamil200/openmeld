"""Acceso al modelo, con presupuesto de tokens por proyecto.

Sin ANTHROPIC_API_KEY (o con OPENMELD_MOCK=1) los agentes usan respuestas de prueba deterministas,
para que todo el equipo pueda correr la app sin gastar ni tener la clave.

Presupuesto: cada proyecto tiene un tope de tokens (OPENMELD_TOKENS_POR_PROYECTO). El orquestador
abre el presupuesto con `presupuesto(uso)` y cada llamada suma lo que el modelo reporta. Al llegar
al tope, `structured` deja de llamar al modelo y el agente usa su respaldo: el producto se entrega
igual, sin gastar de más.
"""
import contextvars
import os
from contextlib import contextmanager
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

MODEL = os.getenv("OPENMELD_MODEL", "claude-opus-5-5")
TOPE_POR_PROYECTO = int(os.getenv("OPENMELD_TOKENS_POR_PROYECTO", "60000"))
TOPE_POR_LLAMADA = int(os.getenv("OPENMELD_TOKENS_POR_LLAMADA", "8000"))

_uso: contextvars.ContextVar[dict | None] = contextvars.ContextVar("openmeld_uso", default=None)


class LLMUnavailable(Exception):
    """El modelo no respondió algo utilizable; el agente debe usar su respaldo."""


def mock_mode() -> bool:
    return os.getenv("OPENMELD_MOCK") == "1" or not os.getenv("ANTHROPIC_API_KEY")


def uso_nuevo() -> dict:
    return {"entrada": 0, "salida": 0, "llamadas": 0, "tope": TOPE_POR_PROYECTO, "agotado": False}


@contextmanager
def presupuesto(uso: dict):
    """Todas las llamadas al modelo dentro del bloque cuentan contra `uso` (se modifica en sitio)."""
    token = _uso.set(uso)
    try:
        yield uso
    finally:
        _uso.reset(token)


_client = None


def _get_client():
    global _client
    if _client is None:
        import anthropic

        _client = anthropic.AsyncAnthropic()
    return _client


async def structured(system: str, prompt: str, schema: type[T], max_tokens: int = TOPE_POR_LLAMADA) -> T:
    """Pide al modelo una respuesta que cumpla el esquema Pydantic dado."""
    if mock_mode():
        raise LLMUnavailable("modo de prueba")
    uso = _uso.get()
    if uso is not None:
        gastado = uso["entrada"] + uso["salida"]
        if gastado + max_tokens > uso["tope"]:
            uso["agotado"] = True
            raise LLMUnavailable("se alcanzó el tope de tokens del proyecto")
    import anthropic

    try:
        response = await _get_client().messages.parse(
            model=MODEL,
            max_tokens=min(max_tokens, TOPE_POR_LLAMADA),
            system=system,
            messages=[{"role": "user", "content": prompt}],
            output_format=schema,
        )
    except anthropic.APIStatusError as exc:
        raise LLMUnavailable(f"error del modelo ({exc.status_code})") from exc
    except anthropic.APIConnectionError as exc:
        raise LLMUnavailable("sin conexión con el modelo") from exc

    if uso is not None:
        uso["entrada"] += response.usage.input_tokens
        uso["salida"] += response.usage.output_tokens
        uso["llamadas"] += 1
    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise LLMUnavailable(f"respuesta no utilizable ({response.stop_reason})")
    return response.parsed_output
