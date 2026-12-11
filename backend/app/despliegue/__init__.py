"""Deployment Manager: despliega la aplicación en la cuenta de hosting del usuario.

OpenForge no aloja las aplicaciones. Cada proveedor sigue el mismo proceso:
conectar cuenta → verificar autorización → preparar → desplegar → consultar estado → URL.
Las credenciales viven solo en el backend y nunca se envían a los modelos.

Vercel: implementado (sube cada archivo de la construcción y crea el despliegue); escrito contra la API
pública de Vercel y sin probar todavía con un token real. Render y Netlify: pendientes.
"""
import hashlib
import json
import os
from pathlib import Path

import httpx

VERCEL = "https://api.vercel.com"


class Vercel:
    id, nombre, implementado = "vercel", "Vercel", True

    def conectado(self) -> bool:
        return bool(os.getenv("VERCEL_TOKEN"))

    def _cabeceras(self) -> dict:
        return {"Authorization": f"Bearer {os.environ['VERCEL_TOKEN']}"}

    def _params(self) -> dict:
        return {"teamId": t} if (t := os.getenv("VERCEL_TEAM_ID")) else {}

    async def verificar(self) -> dict:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.get(f"{VERCEL}/v2/user", headers=self._cabeceras())
        return {"ok": r.status_code == 200, "detalle": "token válido" if r.status_code == 200 else f"Vercel respondió {r.status_code}"}

    async def desplegar(self, carpeta: Path, nombre: str) -> dict:
        archivos = {f.relative_to(carpeta).as_posix(): f.read_bytes() for f in carpeta.rglob("*") if f.is_file()}
        # Aplicación de una página: cualquier ruta que no sea un archivo responde index.html
        archivos.setdefault("vercel.json", json.dumps({"rewrites": [{"source": "/(.*)", "destination": "/index.html"}]}).encode())
        lista = []
        async with httpx.AsyncClient(timeout=60) as c:
            for ruta, datos in archivos.items():
                sha = hashlib.sha1(datos).hexdigest()
                r = await c.post(f"{VERCEL}/v2/files", content=datos, params=self._params(),
                                 headers={**self._cabeceras(), "x-vercel-digest": sha, "Content-Type": "application/octet-stream"})
                if r.status_code >= 400:
                    raise RuntimeError(f"Vercel rechazó {ruta} ({r.status_code})")
                lista.append({"file": ruta, "sha": sha, "size": len(datos)})
            r = await c.post(f"{VERCEL}/v13/deployments", params=self._params(), headers=self._cabeceras(),
                             json={"name": nombre, "files": lista, "target": "production",
                                   "projectSettings": {"framework": None}})
        if r.status_code >= 400:
            raise RuntimeError(f"Vercel no creó el despliegue ({r.status_code}): {r.text[:200]}")
        d = r.json()
        return {"id": d.get("id"), "estado": d.get("readyState"), "url": f"https://{d['url']}" if d.get("url") else None}

    async def estado(self, id_despliegue: str) -> dict:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.get(f"{VERCEL}/v13/deployments/{id_despliegue}", params=self._params(), headers=self._cabeceras())
        d = r.json()
        return {"id": id_despliegue, "estado": d.get("readyState"), "url": f"https://{d['url']}" if d.get("url") else None}


class Pendiente:
    implementado = False

    def __init__(self, id: str, nombre: str, variable: str):
        self.id, self.nombre, self._variable = id, nombre, variable

    def conectado(self) -> bool:
        return bool(os.getenv(self._variable))


PROVEEDORES = {"vercel": Vercel(), "render": Pendiente("render", "Render", "RENDER_API_KEY"),
               "netlify": Pendiente("netlify", "Netlify", "NETLIFY_AUTH_TOKEN")}


def estado() -> list[dict]:
    return [{"id": p.id, "nombre": p.nombre, "conectado": p.conectado(), "implementado": p.implementado}
            for p in PROVEEDORES.values()]
