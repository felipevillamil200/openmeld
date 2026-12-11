"""Acceso al modelo.

Sin ANTHROPIC_API_KEY (o con OPENMELD_MOCK=1) los agentes usan respuestas de prueba deterministas,
para que todo el equipo pueda correr la app sin gastar ni tener la clave.
"""
import os
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

MODEL = os.getenv("OPENMELD_MODEL", "claude-opus-5-5")


class LLMUnavailable(Exception):
    """El modelo no respondió algo utilizable; el agente debe usar su respaldo."""


def mock_mode() -> bool:
    return os.getenv("OPENMELD_MOCK") == "1" or not os.getenv("ANTHROPIC_API_KEY")


_client = None


def _get_client():
    global _client
    if _client is None:
        import anthropic

        _client = anthropic.AsyncAnthropic()
    return _client


async def structured(system: str, prompt: str, schema: type[T], max_tokens: int = 4000) -> T:
    """Pide al modelo una respuesta que cumpla el esquema Pydantic dado."""
    if mock_mode():
        raise LLMUnavailable("modo de prueba")
    import anthropic

    try:
        response = await _get_client().messages.parse(
            model=MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
            output_format=schema,
        )
    except anthropic.APIStatusError as exc:
        raise LLMUnavailable(f"error del modelo ({exc.status_code})") from exc
    except anthropic.APIConnectionError as exc:
        raise LLMUnavailable("sin conexión con el modelo") from exc

    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise LLMUnavailable(f"respuesta no utilizable ({response.stop_reason})")
    return response.parsed_output
