"""Agente Evaluador: compara candidatos (licencia, mantenimiento, tecnología, dependencias y riesgos).

Las reglas deciden qué se puede usar (licencias en herramientas/licencias.py, tecnología y tamaño aquí);
el modelo solo explica cuál conviene. Así un rechazo nunca depende de una opinión.
"""
import asyncio
from datetime import date

from pydantic import BaseModel, Field

from .. import ia
from ..herramientas import github, licencias

CONSTRUCTORES = {"vite": "Vite", "react-scripts": "Create React App", "next": "Next.js", "@angular/cli": "Angular",
                 "@sveltejs/kit": "SvelteKit", "astro": "Astro"}


class Opinion(BaseModel):
    recomendado: str = Field(description="owner/repo del candidato que conviene adaptar")
    por_que: str = Field(description="2 frases para el dueño del negocio, sin tecnicismos")


def _meses_desde(fecha: str) -> int | None:
    try:
        y, m, _ = map(int, fecha.split("-"))
        hoy = date.today()
        return (hoy.year - y) * 12 + hoy.month - m
    except (ValueError, AttributeError):
        return None


async def _ficha(cand: dict, categoria: dict, modo: str) -> dict:
    pkg = await github.archivo_json(cand["repo"], "package.json")
    deps = {**(pkg or {}).get("dependencies", {}), **(pkg or {}).get("devDependencies", {})}
    scripts = (pkg or {}).get("scripts", {})
    lic = licencias.revisar({"licencia": cand["licencia"]}, modo)
    constructor = next((n for k, n in CONSTRUCTORES.items() if k in deps), None)
    riesgos = sorted({motivo for dep, motivo in categoria.get("riesgos_dependencias", {}).items() if dep in deps})
    meses = _meses_desde(cand["ultimo_cambio"])

    criterios = [
        {"nombre": "Licencia", "ok": lic["veredicto"] != "excluida", "detalle": lic["razon"]},
        {"nombre": "Se puede construir", "ok": bool(pkg and "build" in scripts),
         "detalle": (f"package.json con «npm run build» ({constructor or 'otro constructor'})" if pkg and "build" in scripts
                     else "no tiene package.json con un script build" if pkg is not None else "no tiene package.json")},
        {"nombre": "Mantenimiento", "ok": meses is not None and meses <= 30,
         "detalle": f"último cambio hace {meses} meses" if meses is not None else "sin fecha"},
        {"nombre": "Tamaño", "ok": cand["tamano_kb"] < 60000, "detalle": f"{cand['tamano_kb'] // 1024} MB"},
        {"nombre": "Sin servicios externos", "ok": not riesgos,
         "detalle": "; ".join(riesgos) if riesgos else "funciona sin base de datos ni cuentas"},
    ]
    excluido = not criterios[0]["ok"] or not criterios[1]["ok"] or cand["archivado"]
    puntos = (25 * criterios[0]["ok"] + (25 if criterios[1]["ok"] and constructor else 12 * criterios[1]["ok"]) + 15 * criterios[2]["ok"] + 10 * criterios[3]["ok"]
              + 15 * criterios[4]["ok"] + min(10, cand["estrellas"] // 30) + (10 if cand.get("verificada") else 0))
    return {**cand, "licencia_veredicto": lic["veredicto"], "constructor": constructor, "riesgos": riesgos,
            "criterios": criterios, "puntos": 0 if excluido else min(100, puntos), "excluido": excluido,
            "razon_exclusion": next((c["detalle"] for c in criterios[:2] if not c["ok"]),
                                    "el repositorio está archivado" if cand["archivado"] else None)}


async def evaluar(candidatos: list[dict], requisitos: dict, categoria: dict, modo: str) -> dict:
    fichas = list(await asyncio.gather(*(_ficha(c, categoria, modo) for c in candidatos)))
    fichas.sort(key=lambda f: -f["puntos"])
    aptos = [f for f in fichas if not f["excluido"]]
    recomendado, por_que, con_modelo = (aptos[0]["repo"] if aptos else None), "", False
    if aptos:
        resumen = "\n".join(f"- {f['repo']} ({f['puntos']} pts, {f['estrellas']}★, {f['constructor']}): "
                            f"{f['descripcion']} · riesgos: {', '.join(f['riesgos']) or 'ninguno'}" for f in aptos[:5])
        try:
            op = await ia.estructurado(
                "evaluacion", "Eres el Evaluador de OpenForge. Eliges la mejor base open source para adaptar.",
                f"Requisitos del negocio:\n{requisitos}\n\nCandidatos aptos:\n{resumen}\n\n"
                "Elige el que conviene adaptar y explica por qué.", Opinion, max_tokens=800)
            if op.recomendado in {f["repo"] for f in aptos}:
                recomendado, por_que, con_modelo = op.recomendado, op.por_que, True
        except ia.IANoDisponible:
            pass
        if not por_que:
            f = next(f for f in aptos if f["repo"] == recomendado)
            por_que = (f"Obtuvo el mejor puntaje ({f['puntos']}/100): licencia {f['licencia']}, se construye con "
                       f"{f['constructor'] or 'npm'} y {'no necesita servicios externos' if not f['riesgos'] else 'tiene riesgos menores'}.")
    for f in fichas:
        f["recomendado"] = f["repo"] == recomendado
    return {"candidatos": fichas, "recomendado": recomendado, "por_que": por_que, "con_modelo": con_modelo}
