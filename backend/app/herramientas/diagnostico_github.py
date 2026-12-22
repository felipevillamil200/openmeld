"""Diagnóstico determinista de repositorios GitHub para preselección.

Este módulo no ejecuta código ni llama a la IA. Solo transforma metadatos ya
obtenidos de GitHub en señales explicables. Las señales son indicios y nunca
sustituyen la verificación de manifiestos, seguridad o ejecución.
"""
from __future__ import annotations

import re
from datetime import date
from typing import Any


VERSION = 1
_LICENSES = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0", "LGPL-2.1", "LGPL-3.0", "GPL-2.0", "GPL-3.0"}
_STOP = {"para", "sobre", "con", "una", "los", "las", "del", "que", "and", "the", "from", "this", "app", "web"}


def _tokens(value: Any) -> set[str]:
    text = str(value or "").casefold()
    return {x for x in re.findall(r"[a-z0-9áéíóúñ]{3,}", text) if x not in _STOP}


def _months_since(value: Any) -> int | None:
    if not isinstance(value, str) or len(value) < 7:
        return None
    try:
        y, m = int(value[:4]), int(value[5:7])
        today = date.today()
        return max(0, (today.year - y) * 12 + today.month - m)
    except (TypeError, ValueError):
        return None


def _signal(name: str, value: Any, detail: str, points: int, *, status: str = "observado") -> dict:
    return {"nombre": name, "valor": value, "puntos": points, "estado": status, "detalle": detail}


def crear(candidato: dict, requisitos: dict | None = None) -> dict:
    """Build a bounded, explainable GitHub-only diagnostic for one candidate."""
    requisitos = requisitos or {}
    description = candidato.get("descripcion") or candidato.get("descripcion_repo") or ""
    topics = candidato.get("temas") or candidato.get("topics") or []
    language = candidato.get("lenguaje") or candidato.get("language")
    license_id = str(candidato.get("licencia") or "NOASSERTION").upper()
    months = _months_since(candidato.get("ultimo_cambio") or candidato.get("pushed_at"))
    stars = candidato.get("estrellas")
    size = candidato.get("tamano_kb")
    archived = bool(candidato.get("archivado") or candidato.get("archived"))
    text = _tokens(" ".join([description, str(language or ""), " ".join(map(str, topics))]))
    required = _tokens(" ".join(map(str, [
        requisitos.get("tipo"), requisitos.get("objetivo"),
        requisitos.get("funcionalidades"), requisitos.get("stack_requerido"),
    ])))

    points = 0
    evidence: list[dict] = []
    unknown: list[str] = []
    blockers: list[str] = []

    if archived:
        points -= 40
        blockers.append("repositorio_archivado")
        evidence.append(_signal("Mantenimiento", False, "GitHub lo marca como archivado.", -40, status="bloqueo"))
    else:
        points += 10
        evidence.append(_signal("Mantenimiento", True, "GitHub no lo marca como archivado.", 10))

    if months is None:
        unknown.append("fecha_de_actividad")
        evidence.append(_signal("Actividad", None, "GitHub no entregó pushed_at.", 0, status="desconocido"))
    elif months <= 6:
        points += 20
        evidence.append(_signal("Actividad", months, f"Último cambio hace {months} meses.", 20))
    elif months <= 18:
        points += 12
        evidence.append(_signal("Actividad", months, f"Último cambio hace {months} meses.", 12))
    elif months <= 36:
        points += 5
        evidence.append(_signal("Actividad", months, f"Último cambio hace {months} meses.", 5))
    else:
        evidence.append(_signal("Actividad", months, f"Último cambio hace {months} meses.", 0, status="antiguo"))

    if license_id in _LICENSES:
        points += 15
        evidence.append(_signal("Licencia", license_id, "GitHub identificó una licencia SPDX conocida.", 15))
    else:
        unknown.append("licencia")
        evidence.append(_signal("Licencia", license_id, "La licencia no quedó identificada por GitHub.", 0, status="desconocido"))

    if language:
        points += 10
        evidence.append(_signal("Lenguaje principal", language, "GitHub reportó un lenguaje principal.", 10))
    else:
        unknown.append("lenguaje_principal")

    if isinstance(stars, (int, float)):
        star_points = 10 if stars >= 1000 else 7 if stars >= 100 else 3 if stars >= 10 else 0
        points += star_points
        evidence.append(_signal("Interés comunitario", stars, f"{stars} estrellas según GitHub.", star_points))
    else:
        unknown.append("estrellas")

    if isinstance(size, (int, float)) and size > 0:
        points += 5
        evidence.append(_signal("Contenido", size, f"{size} KB reportados por GitHub.", 5))
    else:
        unknown.append("tamano")

    overlap = sorted(required & text)
    if overlap:
        points += min(25, len(overlap) * 5)
        evidence.append(_signal("Coincidencia temática", overlap[:8],
                                f"Coincide con {len(overlap)} términos de los requisitos.", min(25, len(overlap) * 5)))
    elif required:
        unknown.append("coincidencia_tematica")

    score = max(0, min(100, points))
    if blockers:
        recommendation = "descartar_por_metadatos"
    elif score >= 60:
        recommendation = "priorizar_inspeccion"
    elif score >= 35:
        recommendation = "mantener_para_comparacion"
    else:
        recommendation = "baja_prioridad"

    return {
        "version": VERSION,
        "fuente": "github_metadata",
        "repo": candidato.get("repo"),
        "puntuacion_preseleccion": score,
        "recomendacion": recommendation,
        "bloqueos": blockers,
        "evidencia": evidence,
        "desconocido": unknown,
        "nota": "Diagnóstico de metadatos; no demuestra funcionalidad, seguridad ni compatibilidad ejecutable.",
    }
