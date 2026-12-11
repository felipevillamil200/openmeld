"""Agente Investigador: busca en GitHub proyectos completos que sirvan de base.

Combina las búsquedas de la categoría (y, con modelo, búsquedas propuestas a partir de los
requisitos) con las bases ya verificadas, que siempre entran a la evaluación.
"""
from pydantic import BaseModel, Field

from .. import ia
from ..herramientas import github


class Busquedas(BaseModel):
    consultas: list[str] = Field(description="2 o 3 búsquedas en inglés para la API de búsqueda de GitHub, "
                                             "sin calificadores (stars:, size:)")


async def investigar(requisitos: dict, categoria: dict) -> dict:
    consultas = list(categoria["busquedas"])
    con_modelo = False
    try:
        extra = await ia.estructurado(
            "investigacion",
            "Eres el Investigador de OpenForge. Buscas proyectos open source completos en GitHub.",
            f"Requisitos:\n{requisitos}\n\nPropón búsquedas para encontrar un proyecto completo de "
            f"{categoria['que_arma']} hecho con React o Vite, que se pueda adaptar.",
            Busquedas, max_tokens=600)
        consultas = extra.consultas[:3] + consultas
        con_modelo = True
    except ia.IANoDisponible:
        pass
    consultas = [f"{q} {categoria['calificadores']}" for q in consultas[:5]]
    encontrados, fallidas = await github.buscar_repos(consultas)
    nombres = {r["repo"] for r in encontrados}
    for base in categoria.get("bases_verificadas", []):
        if base not in nombres and (r := await github.repo(base)):
            encontrados.append(r)
    for r in encontrados:
        r["verificada"] = r["repo"] in categoria.get("bases_verificadas", [])
    encontrados.sort(key=lambda r: (not r["verificada"], -r["estrellas"]))
    return {"repos": encontrados[:8], "consultas": consultas, "fallidas": fallidas, "con_modelo": con_modelo}
