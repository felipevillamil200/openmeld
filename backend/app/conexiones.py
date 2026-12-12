"""Endpoints para conectar suscripciones de IA vía CLI (header X-Sesion)."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from .ia import sesiones
from .ia.proveedores import CLIS

router = APIRouter(prefix="/api/conexiones", tags=["Conexiones IA"])

# Proveedores anunciados pero aún no cableados (parte 6 / P8)
PROXIMAMENTE = [
    {"id": "cursor", "nombre": "Cursor", "riesgo": "medio", "conectado": False, "disponible": False,
     "aviso": "Próximamente. Verificar doc oficial antes de usarlo.", "proximamente": True},
    {"id": "antigravity", "nombre": "Antigravity", "riesgo": "alto", "conectado": False, "disponible": False,
     "aviso": "Próximamente. Login headless sin documentar; alto riesgo de cuenta.", "proximamente": True},
]


def _sid(x_sesion: str | None) -> str:
    try:
        return sesiones.validar_id(x_sesion or "")
    except ValueError as exc:
        raise HTTPException(400, "Falta o es inválido el header X-Sesion") from exc


def _prov(nombre: str):
    p = CLIS.get(nombre)
    if p is None:
        raise HTTPException(404, f"Proveedor «{nombre}» no existe")
    return p


class CodigoBody(BaseModel):
    codigo: str = Field(min_length=4, max_length=64)


@router.get("", summary="Listar proveedores de conexión")
async def listar(x_sesion: str | None = Header(default=None, alias="X-Sesion")):
    sid = _sid(x_sesion)
    sesiones.limpiar_viejas()
    out = []
    for p in CLIS.values():
        conectado = await p.conectado(sid)
        login_publico = getattr(p, "LOGIN_PUBLICO", True)
        item = {
            "id": p.ID,
            "nombre": p.NOMBRE,
            "riesgo": p.RIESGO,
            "conectado": conectado,
            "disponible": p.disponible() and login_publico,
            "aviso": p.AVISO,
            "proximamente": False,
            "login_publico": login_publico,
        }
        if p.ID == "claude" and getattr(p, "token_equipo", lambda: False)():
            item["modo_equipo"] = True
            item["conectado"] = True
            item["disponible"] = True  # token del equipo en el servidor, sin login web
        out.append(item)
    out.extend(PROXIMAMENTE)
    return out


@router.post("/{proveedor}/iniciar", summary="Iniciar login de la CLI")
async def iniciar(proveedor: str, x_sesion: str | None = Header(default=None, alias="X-Sesion")):
    sid = _sid(x_sesion)
    p = _prov(proveedor)
    if proveedor == "claude":
        # Parte 6: dejamos el login solo para el equipo; el aviso va en la UI.
        pass
    try:
        return await p.iniciar(sid)
    except RuntimeError as exc:
        status = 429 if "demasiadas" in str(exc) else 502
        raise HTTPException(status, str(exc)) from exc


@router.post("/{proveedor}/codigo", summary="Pegar código de autorización")
async def codigo(proveedor: str, body: CodigoBody, x_sesion: str | None = Header(default=None, alias="X-Sesion")):
    sid = _sid(x_sesion)
    p = _prov(proveedor)
    try:
        await p.enviar_codigo(sid, body.codigo)
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc
    return {"ok": True}


@router.get("/{proveedor}/estado", summary="Estado de la conexión")
async def estado(proveedor: str, x_sesion: str | None = Header(default=None, alias="X-Sesion")):
    sid = _sid(x_sesion)
    p = _prov(proveedor)
    if await p.conectado(sid):
        return {"estado": "conectado"}
    from .ia.proveedores import base as base_mod
    if (sid, p.ID) in base_mod._LOGINS:  # noqa: SLF001 — login en curso
        return {"estado": "pendiente"}
    return {"estado": "pendiente"}


@router.delete("/{proveedor}", summary="Desconectar y borrar HOME de la sesión")
async def borrar(proveedor: str, x_sesion: str | None = Header(default=None, alias="X-Sesion")):
    sid = _sid(x_sesion)
    p = _prov(proveedor)
    await p.desconectar(sid)
    return {"ok": True}


async def limpiar_periodico() -> None:
    while True:
        await asyncio.sleep(600)
        sesiones.limpiar_viejas()
