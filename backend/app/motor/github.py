"""Datos vivos de GitHub: licencia, estrellas, último cambio y el texto completo de la licencia.

Si GitHub no responde (sin red o límite de consultas), se usa lo que el catálogo ya tiene registrado y
se marca `fuente: "catalogo"`, para que nadie confunda un dato guardado con uno vivo.
Con GITHUB_TOKEN el límite sube de 60 a 5 000 consultas por hora.
"""
import asyncio
import base64
import os

import httpx

API = "https://api.github.com"


def _cliente() -> httpx.AsyncClient:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "openmeld"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    return httpx.AsyncClient(timeout=8.0, headers=headers)


async def _datos(client: httpx.AsyncClient, pieza: dict) -> dict:
    try:
        r = await client.get(f"{API}/repos/{pieza['repo']}")
        r.raise_for_status()
        d = r.json()
        return {
            **pieza,
            "licencia": (d.get("license") or {}).get("spdx_id") or "NOASSERTION",
            "estrellas": d.get("stargazers_count"),
            "ultimo_cambio": (d.get("pushed_at") or "")[:10],
            "descripcion_repo": d.get("description"),
            "url": d.get("html_url"),
            "fuente": "github",
        }
    except (httpx.HTTPError, ValueError):
        return {**pieza, "licencia": pieza.get("licencia_conocida") or "NOASSERTION", "estrellas": None,
                "ultimo_cambio": None, "descripcion_repo": None,
                "url": f"https://github.com/{pieza['repo']}", "fuente": "catalogo"}


async def consultar(piezas: list[dict]) -> list[dict]:
    """Completa cada pieza del catálogo con sus datos vivos de GitHub."""
    async with _cliente() as client:
        return list(await asyncio.gather(*(_datos(client, p) for p in piezas)))


async def _licencia(client: httpx.AsyncClient, repo: str) -> str | None:
    try:
        r = await client.get(f"{API}/repos/{repo}/license")
        r.raise_for_status()
        return base64.b64decode(r.json()["content"]).decode("utf-8", errors="replace")
    except (httpx.HTTPError, ValueError, KeyError):
        return None


async def textos_de_licencia(repos: list[str]) -> dict[str, str | None]:
    """Descarga el archivo LICENSE de cada repo; None si no se pudo."""
    async with _cliente() as client:
        textos = await asyncio.gather(*(_licencia(client, r) for r in repos))
    return dict(zip(repos, textos))
