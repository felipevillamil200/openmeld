"""Orquestador: corre los agentes en orden y deja un registro de eventos que la web muestra en vivo."""
import asyncio
import re
import secrets
import unicodedata
from datetime import datetime, timezone

import httpx

from .. import store
from . import buscador, disenador, interprete, revisor


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _evento(pid: str, agente: str, estado: str, mensaje: str, datos: dict | None = None) -> None:
    await store.add_event(pid, {"t": _ahora(), "agente": agente, "estado": estado,
                                "mensaje": mensaje, "datos": datos})


def _slug(spec) -> str:
    base = "-".join([spec.tipo_evento, *spec.festejados]) or "evento"
    base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:40] or "evento"
    while True:
        slug = f"{base}-{secrets.token_hex(2)}"
        if not store.slug_taken(slug):
            return slug


async def run(pid: str, public_url: str, api_url: str) -> None:
    project = store.get_project(pid)
    descripcion = project["descripcion"]
    try:
        # 1. Intérprete
        await _evento(pid, "Intérprete", "trabajando", "Leyendo la descripción del evento…")
        spec, con_modelo = await interprete.run(descripcion)
        faltan = [c for c in ("fecha", "hora", "lugar") if not getattr(spec, c)]
        await _evento(pid, "Intérprete", "listo",
                      f"Entendí: {spec.tipo_evento} de {' y '.join(spec.festejados) or '—'}"
                      + ("" if con_modelo else " (modo de prueba, sin modelo)"),
                      {"evento": spec.model_dump(), "faltan": faltan})

        # 2. Buscador
        await _evento(pid, "Buscador", "trabajando", "Buscando plantilla y piezas de código abierto…")
        plantilla, por_que = buscador.elegir_plantilla(spec, descripcion)
        modulos = await buscador.consultar_github(buscador.elegir_modulos(spec, descripcion))
        await _evento(pid, "Buscador", "listo",
                      f"Plantilla «{plantilla['nombre']}» y {len(modulos)} piezas de GitHub",
                      {"plantilla": plantilla["id"], "coincidencias": por_que,
                       "piezas": [{k: m.get(k) for k in ("nombre", "repo", "licencia", "estrellas",
                                                          "ultimo_cambio", "fuente")} for m in modulos]})

        # 3. Revisor
        await _evento(pid, "Revisor", "trabajando", "Revisando licencias de cada pieza…")
        revisadas = [revisor.revisar(m) for m in modulos]
        usadas = [m for m in revisadas if m["veredicto"] != "excluida"]
        excluidas = [m for m in revisadas if m["veredicto"] == "excluida"]
        await _evento(pid, "Revisor", "aviso" if excluidas else "listo",
                      f"{len(usadas)} aprobadas, {len(excluidas)} excluidas",
                      {"piezas": [{k: m[k] for k in ("nombre", "repo", "licencia", "veredicto", "razon")}
                                  for m in revisadas]})

        # 4. Diseñador
        await _evento(pid, "Diseñador", "trabajando", "Escribiendo los textos y eligiendo colores…")
        textos, con_modelo = await disenador.run(spec)
        await _evento(pid, "Diseñador", "listo", f"«{textos.titulo}»", {"textos": textos.model_dump()})

        # 5. Publicador
        await _evento(pid, "Publicador", "trabajando", "Publicando la invitación…")
        slug = _slug(spec)
        invitation = {
            "slug": slug,
            "evento": spec.model_dump(),
            "textos": textos.model_dump(),
            "plantilla": {k: plantilla[k] for k in ("id", "nombre", "colores", "modelo")},
            "modulos": [m["id"] for m in usadas],
            "creditos": [{"nombre": m["nombre"], "repo": m["repo"], "licencia": m["licencia"]} for m in usadas],
        }
        await store.update(pid, slug=slug, invitation=invitation)
        url = f"{public_url.rstrip('/')}/i/{slug}"
        await _evento(pid, "Publicador", "listo", f"Publicada en {url}", {"url": url, "slug": slug})

        # 6. Verificador
        await _evento(pid, "Verificador", "trabajando", "Comprobando que la invitación responde…")
        ok = await _verificar(api_url, slug)
        if not ok:
            raise RuntimeError("la invitación publicada no responde")
        avisos = [f"Falta {c}: complétalo en el panel." for c in faltan]
        await _evento(pid, "Verificador", "aviso" if avisos else "listo",
                      "La invitación responde correctamente" + (". " + " ".join(avisos) if avisos else ""),
                      {"avisos": avisos})
        await store.update(pid, status="listo", url=url)
    except Exception as exc:  # el error se muestra en la web en lugar de perderse
        await _evento(pid, "Orquestador", "error", f"Se detuvo: {exc}")
        await store.update(pid, status="error")


async def _verificar(api_url: str, slug: str) -> bool:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{api_url.rstrip('/')}/api/invitations/{slug}")
            return r.status_code == 200 and r.json().get("slug") == slug
    except httpx.HTTPError:
        # Si el servidor no puede llamarse a sí mismo (p. ej. detrás de un proxy), revisa el almacén.
        await asyncio.sleep(0)
        return store.project_by_slug(slug) is not None
