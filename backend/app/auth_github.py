"""GitHub Device Flow con entrega recuperable y credenciales cifradas en Windows."""
from __future__ import annotations

import asyncio
import math
import os
import secrets
import time
from datetime import datetime, timezone
from typing import Any
from weakref import WeakValueDictionary

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from . import github_sesiones as almacen

router = APIRouter(prefix="/api/auth/github", tags=["Autenticación"])
COOKIE = "openmeld_github_session"
FLOW_COOKIE = "openmeld_github_flow"
TTL = 30 * 24 * 3600
_VERIFICADAS: dict[str, float] = {}
_LOCKS: WeakValueDictionary[str, asyncio.Lock] = WeakValueDictionary()
NO_STORE = {"Cache-Control": "no-store"}


class DevicePoll(BaseModel):
    device_code: str = Field(min_length=10, max_length=200)


def _traza(evento: str, estado: str = "") -> None:
    """Only fixed labels and HTTP statuses; no tokens, codes, IDs or profiles."""
    if not almacen.persistente():
        return
    try:
        p = almacen.ruta().with_name("github-auth.log")
        p.parent.mkdir(parents=True, exist_ok=True)
        # Small local diagnostic, independent of authentication success.
        if p.exists() and p.stat().st_size > 256 * 1024:
            p.write_text("", encoding="utf-8")
        with p.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat()} pid={os.getpid()} {evento} {estado}\n")
    except OSError:
        pass


def _configurada() -> bool:
    return bool(os.getenv("GITHUB_CLIENT_ID"))


def _sid(request: Request) -> str | None:
    return request.cookies.get(COOKIE)


def _flow(request: Request) -> str | None:
    return request.cookies.get(FLOW_COOKIE)


def _cookie(response, request, nombre, valor, max_age):
    response.set_cookie(nombre, valor, max_age=max_age, httponly=True,
                        samesite="lax", secure=request.url.scheme == "https", path="/")


def _operacion(fn, *args):
    try:
        return fn(*args)
    except almacen.ErrorAlmacen as exc:
        _traza("almacen", "error")
        raise HTTPException(503, "No se pudo acceder al almacenamiento seguro de GitHub. OpenMeld puede reintentar.") from exc


def sesion(request: Request) -> dict[str, Any] | None:
    return _operacion(almacen.obtener, _sid(request))


def identidad(request: Request) -> str | None:
    item = sesion(request)
    return f"github:{item['usuario']['id']}" if item else None


def token_para_sid(sid: str | None) -> str | None:
    return _operacion(almacen.token_para_identidad, sid)


def _respuesta_sesion(request: Request, sid: str, item: dict[str, Any]) -> JSONResponse:
    response = JSONResponse({"autenticado": True, **item["usuario"]}, headers=NO_STORE)
    _cookie(response, request, COOKIE, sid, max(1, math.ceil(item["expira"] - time.time())))
    return response


async def _crear_sesion(request: Request, token: str,
                        flujo: tuple[str, dict[str, Any]] | None = None) -> JSONResponse:
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            user_response = await client.get(
                "https://api.github.com/user",
                headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}"},
            )
        _traza("perfil_github", f"http_{user_response.status_code}")
        if user_response.status_code == 401:
            raise HTTPException(401, "GitHub rechazó la autorización. Genera un nuevo código.")
        if user_response.status_code != 200:
            raise HTTPException(503, "GitHub no pudo confirmar el perfil todavía. Se reintentará.")
        usuario = user_response.json()
        if not isinstance(usuario, dict) or not str(usuario.get("id", "")).isdigit():
            raise ValueError("Perfil incompleto")
    except (httpx.HTTPError, ValueError) as exc:
        _traza("perfil_github", "error_temporal")
        raise HTTPException(503, "No se pudo consultar el perfil de GitHub. Se reintentará.") from exc
    session_id = secrets.token_urlsafe(32)
    item = {
        "token": token,
        "usuario": {"id": str(usuario["id"]), "login": usuario.get("login"),
                    "avatar_url": usuario.get("avatar_url")},
        "identidad": f"github:{usuario['id']}",
        "expira": time.time() + TTL,
    }
    anterior = _sid(request)
    completado = None
    if flujo:
        flow, estado = flujo
        # Remove the provider's temporary code and duplicate token at commit.
        final = {k: v for k, v in estado.items() if k not in ("token", "codigo_github")}
        final["sid"] = session_id
        completado = (flow, final)
    _operacion(almacen.guardar, session_id, item, anterior, completado)
    _VERIFICADAS.pop(anterior or "", None)
    _VERIFICADAS[session_id] = time.monotonic() + 300
    _traza("sesion_guardada", "sqlite_dpapi" if almacen.persistente() else "memoria")
    return _respuesta_sesion(request, session_id, item)


def _publico(flow: str, estado: dict[str, Any]) -> dict[str, Any]:
    # The browser receives an OpenMeld handle, never the upstream device code.
    return {"estado": "pendiente", "device_code": flow, "user_code": estado["user_code"],
            "verification_uri": estado["verification_uri"],
            "expires_in": max(0, math.ceil(estado["expira"] - time.time())),
            "interval": estado["intervalo"], "completando": bool(estado.get("sid") or estado.get("token"))}


def _espera(estado, detalle=None):
    body = {"estado": "pendiente", "interval": estado["intervalo"]}
    if detalle:
        body["detalle"] = detalle
    return JSONResponse(body, headers=NO_STORE)


@router.get("/start")
async def github_start(request: Request):
    if not _configurada():
        raise HTTPException(503, "El inicio de sesión con GitHub todavía no está configurado.")
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                "https://github.com/login/device/code",
                data={"client_id": os.environ["GITHUB_CLIENT_ID"], "scope": "read:user"},
                headers={"Accept": "application/json"},
            )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict) or not data.get("device_code") or not data.get("user_code"):
            raise ValueError("Código ausente")
        # GitHub's official fixed device activation page avoids opening arbitrary URLs.
        flow = secrets.token_urlsafe(32)
        estado = {
            "codigo_github": data["device_code"], "user_code": data["user_code"],
            "verification_uri": "https://github.com/login/device",
            "expira": time.time() + min(1800, max(1, int(data.get("expires_in", 900)))),
            "intervalo": max(5, int(data.get("interval", 5))), "siguiente": 0.0,
        }
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        _traza("inicio", "error_github")
        raise HTTPException(502, "GitHub no pudo generar el código. Inténtalo de nuevo.") from exc
    _operacion(almacen.guardar_flujo, flow, estado)
    anterior = _flow(request)
    if anterior:
        _operacion(almacen.borrar_flujo, anterior)
    respuesta = JSONResponse(_publico(flow, estado), headers=NO_STORE)
    _cookie(respuesta, request, FLOW_COOKIE, flow, math.ceil(estado["expira"] - time.time()))
    _traza("inicio", "codigo_generado")
    return respuesta


@router.get("/pending")
async def github_pending(request: Request):
    flow = _flow(request)
    estado = _operacion(almacen.obtener_flujo, flow)
    if not estado:
        return JSONResponse({"estado": "ninguno"}, headers=NO_STORE)
    if estado.get("sid") and not _operacion(almacen.obtener, estado["sid"]):
        _operacion(almacen.borrar_flujo, flow)
        return JSONResponse({"estado": "ninguno"}, headers=NO_STORE)
    return JSONResponse(_publico(flow, estado), headers=NO_STORE)


@router.post("/poll")
async def github_poll(body: DevicePoll, request: Request):
    if not _configurada():
        raise HTTPException(503, "El inicio de sesión con GitHub todavía no está configurado.")
    flow = _flow(request)
    if not flow or not secrets.compare_digest(flow.encode(), body.device_code.encode()):
        _traza("poll", "cookie_proceso_ausente_o_distinta")
        raise HTTPException(403, "OpenMeld no recibió la cookie de autorización. Mantén esta misma pestaña y permite las cookies de localhost.")
    lock = _LOCKS.setdefault(flow, asyncio.Lock())
    async with lock:
        estado = _operacion(almacen.obtener_flujo, flow)
        if not estado:
            _traza("poll", "codigo_caducado")
            raise HTTPException(410, "El código de GitHub caducó. Genera uno nuevo.")
        if estado.get("sid"):
            item = _operacion(almacen.obtener, estado["sid"])
            if not item:
                _operacion(almacen.borrar_flujo, flow)
                raise HTTPException(410, "La sesión ya no está vigente. Genera un nuevo código.")
            _traza("poll", "entrega_repetida")
            return _respuesta_sesion(request, estado["sid"], item)
        ahora = time.time()
        if ahora < estado["siguiente"]:
            return _espera(estado)
        estado["siguiente"] = ahora + estado["intervalo"]
        _operacion(almacen.guardar_flujo, flow, estado)
        token = estado.get("token")
        if not token:
            try:
                async with httpx.AsyncClient(timeout=20) as client:
                    response = await client.post(
                        "https://github.com/login/oauth/access_token",
                        data={"client_id": os.environ["GITHUB_CLIENT_ID"],
                              "device_code": estado["codigo_github"],
                              "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
                        headers={"Accept": "application/json"},
                    )
                data = response.json()
                if not isinstance(data, dict):
                    raise ValueError("Respuesta inválida")
            except (httpx.HTTPError, ValueError):
                _traza("intercambio", "error_temporal")
                return _espera(estado, "GitHub no respondió. Reintentando sin pedirte otro código.")
            error = data.get("error")
            if error == "authorization_pending":
                _traza("intercambio", "esperando_autorizacion")
                return _espera(estado)
            if error == "slow_down":
                estado["intervalo"] += 5
                estado["siguiente"] = time.time() + estado["intervalo"]
                _operacion(almacen.guardar_flujo, flow, estado)
                _traza("intercambio", "esperar_mas")
                return _espera(estado)
            if response.status_code == 429 or response.status_code >= 500 or error in ("server_error", "temporarily_unavailable"):
                _traza("intercambio", "error_temporal")
                return _espera(estado, "GitHub está temporalmente ocupado. Reintentando.")
            if error:
                razones = {
                    "access_denied": "La autorización fue rechazada en GitHub.",
                    "expired_token": "El código de GitHub caducó.",
                    "incorrect_device_code": "El código de autorización ya no es válido.",
                    "incorrect_client_credentials": "GitHub rechazó la configuración de OpenMeld.",
                    "device_flow_disabled": "El inicio por código no está habilitado en GitHub.",
                    "unsupported_grant_type": "GitHub no admite el flujo configurado.",
                }
                _traza("intercambio", error if isinstance(error, str) and error in razones else "error_desconocido")
                _operacion(almacen.borrar_flujo, flow)
                raise HTTPException(410 if error == "expired_token" else 401,
                                    razones.get(error, "GitHub no pudo completar la autorización."))
            token = data.get("access_token")
            if not isinstance(token, str) or not token:
                _traza("intercambio", f"sin_token_http_{response.status_code}")
                return _espera(estado, "GitHub aún no devolvió la autorización. Reintentando.")
            # GitHub consumes the device code. Keep the granted token encrypted
            # before requesting the profile, so a timeout/restart is recoverable.
            estado["token"] = token
            _operacion(almacen.guardar_flujo, flow, estado)
            _traza("intercambio", "token_recibido")
        try:
            return await _crear_sesion(request, token, (flow, estado))
        except HTTPException as exc:
            if exc.status_code == 503:
                return _espera(estado, "Autorización recibida. Estamos guardando tu sesión; no vuelvas a autorizar.")
            if exc.status_code == 401:
                _operacion(almacen.borrar_flujo, flow)
            raise


async def _revalidar(sid: str, item: dict[str, Any]) -> None:
    if not almacen.persistente():
        return
    ahora = time.monotonic()
    if _VERIFICADAS.get(sid, 0) > ahora:
        return
    for clave, vence in list(_VERIFICADAS.items()):
        if vence <= ahora:
            _VERIFICADAS.pop(clave, None)
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get(
                "https://api.github.com/user",
                headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {item['token']}"},
            )
        perfil = r.json() if r.status_code == 200 else {}
        otro = isinstance(perfil, dict) and perfil.get("id") is not None and str(perfil["id"]) != item["usuario"]["id"]
        if r.status_code == 401 or otro:
            _traza("revalidacion", "rechazo_github" if r.status_code == 401 else "identidad_distinta")
            _operacion(almacen.borrar, sid)
            _VERIFICADAS.pop(sid, None)
        elif r.status_code == 200 and isinstance(perfil, dict) and perfil.get("id") is not None:
            _VERIFICADAS[sid] = ahora + 300
        else:
            _VERIFICADAS[sid] = ahora + 30
            _traza("revalidacion", f"temporal_http_{r.status_code}")
    except (httpx.HTTPError, ValueError):
        _VERIFICADAS[sid] = ahora + 30
        _traza("revalidacion", "error_temporal")


@router.get("/me")
async def github_me(request: Request):
    item = sesion(request)
    if item:
        await _revalidar(_sid(request) or "", item)
        item = sesion(request)
    estado = "activa" if item else "cookie_no_vigente" if _sid(request) else "sin_cookie"
    if _sid(request) or _flow(request):
        _traza("me", estado)
    data = ({"autenticado": True, "configurada": True, **item["usuario"]}
            if item else {"autenticado": False, "configurada": _configurada(), "motivo": estado})
    data["persistencia"] = "cifrada" if almacen.persistente() else "memoria"
    return JSONResponse(data, headers=NO_STORE)


@router.post("/logout")
async def github_logout(request: Request):
    sid = _sid(request)
    _operacion(almacen.borrar_flujo, _flow(request))
    _operacion(almacen.borrar, sid)
    _VERIFICADAS.pop(sid or "", None)
    _traza("logout", "explicito")
    response = JSONResponse({"ok": True}, headers=NO_STORE)
    for nombre in (COOKIE, FLOW_COOKIE):
        response.delete_cookie(nombre, path="/", httponly=True, samesite="lax",
                               secure=request.url.scheme == "https")
    return response
