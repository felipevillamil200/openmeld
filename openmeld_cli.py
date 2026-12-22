#!/usr/bin/env python3
"""CLI local de OpenMeld para IDEs y agentes con terminal.

No expone una API ni abre un servidor: lee el mismo almacén local que usa OpenMeld.
Todas las salidas pueden pedirse como JSON con --json.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import secrets
import sys
import time
import webbrowser
from pathlib import Path
from typing import Any

# El CLI local debe usar el almacén persistente de usuario, no fixtures del checkout.
os.environ.setdefault("OPENFORGE_LOCAL", "1")

import httpx  # noqa: E402
from backend.app import github_sesiones, store  # noqa: E402


def _cargar() -> None:
    store.load()


def _identidades() -> list[dict[str, Any]]:
    return github_sesiones.identidades_activas()


def _requiere_login() -> list[dict[str, Any]]:
    identidades = _identidades()
    if not identidades:
        raise SystemExit("Debes iniciar sesión con GitHub para usar proyectos de OpenMeld. Ejecuta: openmeld login")
    return identidades


def _es_del_usuario(p: dict[str, Any], identidades: list[dict[str, Any]]) -> bool:
    propietario = (p.get("conexion") or {}).get("sesion")
    return isinstance(propietario, str) and propietario in {i.get("identidad") for i in identidades}


def _proyectos(identidades: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    return [p for p in store._db.get("projects", {}).values()
            if not p.get("eliminado_en") and (identidades is None or _es_del_usuario(p, identidades))]


def _config_path() -> Path:
    return Path.cwd() / ".openmeld" / "project.json"


def _configurar_proyecto(pid: str) -> Path:
    ruta = _config_path()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps({"project_id": pid}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return ruta


def _config_id() -> str | None:
    try:
        data = json.loads(_config_path().read_text(encoding="utf-8"))
        return data.get("project_id") if isinstance(data.get("project_id"), str) else None
    except (OSError, json.JSONDecodeError):
        return None


def _buscar(pid: str, identidades: list[dict[str, Any]]) -> dict[str, Any]:
    proyecto = store.get_project(pid)
    if not proyecto or proyecto.get("eliminado_en"):
        raise SystemExit(f"No encontré el proyecto activo: {pid}")
    if not _es_del_usuario(proyecto, identidades):
        raise SystemExit("No puedes acceder a este proyecto: no pertenece a tu cuenta de GitHub.")
    return proyecto


def _titulo(p: dict[str, Any]) -> str:
    return ((p.get("requisitos") or {}).get("nombre_negocio")
            or p.get("descripcion")
            or "Proyecto sin título").strip()


def _siguiente(p: dict[str, Any]) -> str:
    status = p.get("status")
    if status == "entrevista":
        return "Responder la entrevista guardada."
    if status == "esperando_aprobacion":
        return "Revisar y elegir repositorios; después abrir la orquestación."
    if status == "orquestacion":
        return "Revisar modelos y preparar el plan de ensamblaje."
    if status == "trabajando":
        return "Consultar eventos; hay una operación en curso."
    if status == "pausado":
        return "Reanudar el plan cuando quieras continuar."
    if status == "listo":
        return "Revisar la entrega y el informe final."
    if status == "error":
        return "Revisar el error guardado y retomar la etapa indicada."
    return "Consultar el proyecto y decidir el siguiente paso."


def _resumen(p: dict[str, Any]) -> dict[str, Any]:
    eventos = p.get("events") or []
    return {
        "project_id": p.get("id"),
        "title": _titulo(p),
        "description": p.get("descripcion", ""),
        "status": p.get("status", "error"),
        "stage": p.get("etapa_orquestacion"),
        "updated": eventos[-1].get("t") if eventos else p.get("creado"),
        "selected_repositories": p.get("seleccion") or [],
        "models": p.get("roles_ia") or {},
        "next_action": _siguiente(p),
    }



def _iniciar_sesion(json_mode: bool) -> int:
    client_id = os.getenv("GITHUB_CLIENT_ID")
    if not client_id:
        raise SystemExit("GitHub no está configurado para OpenMeld. Define GITHUB_CLIENT_ID en el entorno local.")
    try:
        respuesta = httpx.post(
            "https://github.com/login/device/code",
            data={"client_id": client_id, "scope": "read:user"},
            headers={"Accept": "application/json"},
            timeout=20,
        )
        respuesta.raise_for_status()
        datos = respuesta.json()
        device_code = datos["device_code"]
        user_code = datos["user_code"]
        intervalo = max(5, int(datos.get("interval", 5)))
        expira = time.time() + int(datos.get("expires_in", 900))
    except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit("GitHub no pudo iniciar el acceso por código. Inténtalo de nuevo.") from exc

    url = "https://github.com/login/device"
    if not json_mode:
        print(f"Abre {url} e introduce el código: {user_code}")
        print("OpenMeld esperará la autorización sin mostrar ni guardar el token en la terminal.")
    try:
        webbrowser.open(url)
    except webbrowser.Error:
        pass

    token = None
    while time.time() < expira:
        time.sleep(intervalo)
        try:
            respuesta = httpx.post(
                "https://github.com/login/oauth/access_token",
                data={"client_id": client_id, "device_code": device_code, "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
                headers={"Accept": "application/json"},
                timeout=20,
            )
            datos = respuesta.json()
        except (httpx.HTTPError, ValueError):
            continue
        if datos.get("access_token"):
            token = datos["access_token"]
            break
        if datos.get("error") in ("expired_token", "access_denied"):
            raise SystemExit("GitHub no autorizó el acceso. Ejecuta openmeld login para intentarlo otra vez.")
    if not token:
        raise SystemExit("El código de GitHub caducó. Ejecuta openmeld login para generar uno nuevo.")

    try:
        perfil = httpx.get(
            "https://api.github.com/user",
            headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}"},
            timeout=20,
        )
        perfil.raise_for_status()
        usuario = perfil.json()
        github_id = str(usuario["id"])
        item = {
            "token": token,
            "usuario": {"id": github_id, "login": usuario.get("login"), "avatar_url": usuario.get("avatar_url")},
            "identidad": f"github:{github_id}",
            "expira": time.time() + 30 * 24 * 3600,
        }
        github_sesiones.guardar(secrets.token_urlsafe(32), item)
    except (httpx.HTTPError, KeyError, TypeError, ValueError, github_sesiones.ErrorAlmacen) as exc:
        raise SystemExit("GitHub autorizó el acceso, pero OpenMeld no pudo guardar la sesión segura.") from exc
    resultado = {"autenticado": True, "identidad": item["identidad"], "login": usuario.get("login"), "mensaje": "Sesión guardada de forma cifrada en este equipo."}
    _salida(resultado, json_mode, f"Sesión iniciada con GitHub: {usuario.get('login')}")
    return 0


def _estado_auth(json_mode: bool) -> int:
    identidades = _identidades()
    resultado = {"autenticado": bool(identidades), "identidades": identidades, "requiere_login": True}
    _salida(resultado, json_mode, "\n".join(f"Sesión activa: {i.get('login') or i.get('identidad')}" for i in identidades) or "Sin sesión de GitHub. Ejecuta: openmeld login")
    return 0

def _contexto(p: dict[str, Any]) -> dict[str, Any]:
    eventos = p.get("events") or []
    requisitos = p.get("requisitos") or {}
    return {
        **_resumen(p),
        "requirements": requisitos,
        "selected_repositories": p.get("seleccion") or [],
        "plan": p.get("plan_integracion"),
        "last_events": eventos[-20:],
        "error": p.get("error") or p.get("error_plan"),
    }


def _salida(data: Any, json_mode: bool, human: str | None = None) -> None:
    if json_mode:
        print(json.dumps(data, ensure_ascii=False, indent=2, default=str))
    elif human is not None:
        print(human)
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="openmeld", description="Continúa proyectos locales de OpenMeld desde cualquier IDE.")
    parser.add_argument("--json", action="store_true", help="Devuelve una respuesta JSON para agentes.")
    sub = parser.add_subparsers(dest="command", required=True)
    login = sub.add_parser("login", help="Inicia sesión obligatoria con GitHub.")
    login.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    auth = sub.add_parser("auth", help="Consulta la autenticación local.")
    auth_sub = auth.add_subparsers(dest="auth_command", required=True)
    auth_status = auth_sub.add_parser("status", help="Muestra la sesión de GitHub activa.")
    auth_status.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)

    for name, help_text in (("doctor", "Comprueba que el CLI encuentra el almacén local."), ("projects", "Lista proyectos activos."), ("trash", "Lista proyectos en la papelera.")):
        cmd = sub.add_parser(name, aliases=["list"] if name == "projects" else [], help=help_text)
        cmd.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    init = sub.add_parser("init", help="Vincula la carpeta actual a un proyecto local.")
    init.add_argument("project_id")
    init.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)

    for name, help_text in (
        ("status", "Muestra el estado resumido de un proyecto."),
        ("resume", "Devuelve el contexto necesario para que un agente continúe un proyecto."),
        ("models", "Muestra los modelos guardados por rol."),
        ("events", "Muestra los últimos eventos del proyecto."),
        ("watch", "Observa el progreso y los eventos del proyecto en tiempo real."),
    ):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("project_id", nargs=None if name not in ("resume", "watch") else "?")
        cmd.add_argument("--limit", type=int, default=20, help="Máximo de eventos (solo events).")
        cmd.add_argument("--interval", type=float, default=2.0, help="Segundos entre consultas (solo watch).")
        cmd.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    _cargar()
    json_mode = bool(args.json)

    if args.command == "login":
        return _iniciar_sesion(json_mode)
    if args.command == "auth" and args.auth_command == "status":
        return _estado_auth(json_mode)

    if args.command == "doctor":
        data = {
            "ok": True,
            "cli": "openmeld",
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "data_file": str(store.DATA_FILE),
            "data_exists": store.DATA_FILE.exists(),
            "github_login_required": True,
            "github_authenticated": bool(_identidades()),
        }
        _salida(data, json_mode, f"OpenMeld CLI OK\nDatos: {data['data_file']}\nGitHub: {'iniciada' if data['github_authenticated'] else 'inicia sesión con GitHub' }")
        return 0

    identidades = _requiere_login()

    if args.command in ("projects", "list"):
        data = [_resumen(p) for p in sorted(_proyectos(identidades), key=lambda x: x.get("creado", ""), reverse=True)]
        _salida(data, json_mode, "\n".join(f"{p['project_id']}  {p['status']:<24}  {p['title']}" for p in data) or "No hay proyectos activos.")
        return 0

    if args.command == "trash":
        data = [_resumen(p) | {"deleted_at": p.get("eliminado_en")} for p in store._db.get("projects", {}).values() if p.get("eliminado_en") and _es_del_usuario(p, identidades)]
        _salida(data, json_mode, "\n".join(f"{p['project_id']}  {p['title']}  eliminado {p.get('deleted_at', '')}" for p in data) or "La papelera está vacía.")
        return 0

    if args.command == "init":
        proyecto = _buscar(args.project_id, identidades)
        ruta = _configurar_proyecto(proyecto["id"])
        _salida({"ok": True, "project_id": proyecto["id"], "config": str(ruta)}, json_mode, f"Carpeta vinculada a {_titulo(proyecto)}\\nConfiguración: {ruta}")
        return 0

    project_id = args.project_id or _config_id()
    if not project_id:
        raise SystemExit("Indica <project_id> o ejecuta openmeld init <project_id> en esta carpeta.")
    proyecto = _buscar(project_id, identidades)
    if args.command == "status":
        _salida(_resumen(proyecto), json_mode)
    elif args.command == "resume":
        _salida(_contexto(proyecto), json_mode)
    elif args.command == "models":
        _salida({"project_id": proyecto["id"], "mode": proyecto.get("modo_orquestacion", "auto"), "models": proyecto.get("roles_ia") or {}, "default": {"provider": proyecto.get("proveedor_ia"), "model": proyecto.get("modelo_ia")}}, json_mode)
    elif args.command == "events":
        eventos = (proyecto.get("events") or [])[-max(1, args.limit):]
        _salida({"project_id": proyecto["id"], "events": eventos}, json_mode)
    elif args.command == "watch":
        intervalo = max(0.5, args.interval)
        vistos = 0
        terminales = {"listo", "error", "pausado"}
        while True:
            _cargar()
            proyecto = _buscar(project_id, _identidades())
            eventos = proyecto.get("events") or []
            nuevos = eventos[vistos:]
            datos = _resumen(proyecto) | {"events": nuevos}
            if json_mode:
                print(json.dumps(datos, ensure_ascii=False, default=str))
            else:
                marca = datos.get("updated") or "sin fecha"
                print(f"[{marca}] {datos['status']} · {datos.get('stage') or 'sin etapa'} · {datos['next_action']}")
                for evento in nuevos:
                    mensaje = evento.get("mensaje") or evento.get("detalle") or evento.get("evento") or "Actualización registrada"
                    print(f"  - {mensaje}")
            vistos = len(eventos)
            if proyecto.get("status") in terminales:
                break
            time.sleep(intervalo)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
