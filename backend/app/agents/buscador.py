"""Agente Buscador: elige plantilla y piezas de código abierto del catálogo curado.

Justifica cada pieza con datos vivos de GitHub (licencia, estrellas, último cambio). Si GitHub no
responde, usa la licencia que el catálogo ya tiene registrada y lo dice.
"""
import asyncio
import json
import os
from pathlib import Path

import httpx

from ..models import EventSpec

CATALOGO = json.loads((Path(__file__).resolve().parent.parent / "catalog.json").read_text(encoding="utf-8"))


def elegir_plantilla(spec: EventSpec, descripcion: str) -> tuple[dict, list[str]]:
    texto = " ".join([descripcion, spec.tema, spec.tipo_evento, *spec.colores]).lower()
    puntuadas = []
    for p in CATALOGO["plantillas"]:
        coincidencias = [w for w in p["palabras"] if w in texto]
        puntuadas.append((len(coincidencias), p, coincidencias))
    puntuadas.sort(key=lambda x: x[0], reverse=True)
    _, mejor, por_que = puntuadas[0]
    return mejor, por_que


def elegir_modulos(spec: EventSpec, descripcion: str) -> list[dict]:
    texto = descripcion.lower()
    elegidos = []
    for m in CATALOGO["modulos"]:
        if m.get("siempre") or (m["id"] == "album_fotos" and spec.pide_fotos) or any(
            w in texto for w in m.get("palabras", [])
        ):
            elegidos.append(dict(m))
    return elegidos


async def _datos_github(client: httpx.AsyncClient, modulo: dict) -> dict:
    try:
        r = await client.get(f"https://api.github.com/repos/{modulo['repo']}")
        r.raise_for_status()
        d = r.json()
        return {
            **modulo,
            "licencia": (d.get("license") or {}).get("spdx_id") or "NOASSERTION",
            "estrellas": d.get("stargazers_count"),
            "ultimo_cambio": (d.get("pushed_at") or "")[:10],
            "url": d.get("html_url"),
            "fuente": "github",
        }
    except (httpx.HTTPError, ValueError):
        return {**modulo, "licencia": modulo["licencia_conocida"], "estrellas": None,
                "ultimo_cambio": None, "url": f"https://github.com/{modulo['repo']}", "fuente": "catalogo"}


async def consultar_github(modulos: list[dict]) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    async with httpx.AsyncClient(timeout=6.0, headers=headers) as client:
        return await asyncio.gather(*(_datos_github(client, m) for m in modulos))
