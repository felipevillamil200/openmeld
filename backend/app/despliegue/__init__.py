"""Deployment Manager: despliega la aplicación en la cuenta de hosting del usuario.

OpenForge no aloja las aplicaciones. Cada proveedor implementa el mismo proceso:
seleccionar → conectar cuenta → verificar autorización → preparar → desplegar → consultar estado → URL.
Las credenciales viven solo en el backend y nunca se envían a los modelos.

Estado del MVP: Vercel es el primer conector y todavía está pendiente; Render y Netlify, después.
"""
import os
from dataclasses import dataclass


@dataclass
class Proveedor:
    id: str
    nombre: str
    variable_token: str
    implementado: bool = False

    def conectado(self) -> bool:
        return bool(os.getenv(self.variable_token))

    async def desplegar(self, carpeta_dist: str, nombre: str) -> dict:
        raise NotImplementedError(f"El conector de {self.nombre} todavía no está implementado.")


PROVEEDORES = {
    "vercel": Proveedor("vercel", "Vercel", "VERCEL_TOKEN"),
    "render": Proveedor("render", "Render", "RENDER_API_KEY"),
    "netlify": Proveedor("netlify", "Netlify", "NETLIFY_AUTH_TOKEN"),
}


def estado() -> list[dict]:
    return [{"id": p.id, "nombre": p.nombre, "conectado": p.conectado(), "implementado": p.implementado}
            for p in PROVEEDORES.values()]
