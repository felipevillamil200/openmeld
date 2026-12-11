"""Almacén simple en un archivo JSON.

Suficiente para la demo y fácil de cambiar por Supabase después: todas las lecturas y escrituras
pasan por este módulo.
"""
import asyncio
import json
import os
from pathlib import Path
from typing import Any

DATA_FILE = Path(os.getenv("OPENFORGE_DATA", Path(__file__).resolve().parent.parent / "data" / "db.json"))

_lock = asyncio.Lock()
_db: dict[str, Any] = {"projects": {}, "slugs": {}}


def load() -> None:
    global _db
    if DATA_FILE.exists():
        _db = json.loads(DATA_FILE.read_text(encoding="utf-8"))


def _save() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(_db, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(DATA_FILE)


def get_project(project_id: str) -> dict | None:
    return _db["projects"].get(project_id)


def project_by_slug(slug: str) -> dict | None:
    pid = _db["slugs"].get(slug)
    return _db["projects"].get(pid) if pid else None


def slug_taken(slug: str) -> bool:
    return slug in _db["slugs"]


async def put_project(project: dict) -> None:
    async with _lock:
        _db["projects"][project["id"]] = project
        if project.get("slug"):
            _db["slugs"][project["slug"]] = project["id"]
        _save()


async def update(project_id: str, **fields: Any) -> dict:
    async with _lock:
        project = _db["projects"][project_id]
        project.update(fields)
        if project.get("slug"):
            _db["slugs"][project["slug"]] = project_id
        _save()
        return project


async def add_event(project_id: str, event: dict) -> None:
    async with _lock:
        _db["projects"][project_id]["events"].append(event)
        _save()


async def mutate(project_id: str, fn) -> Any:
    """Aplica fn(project) bajo el candado y guarda. Devuelve lo que devuelva fn."""
    async with _lock:
        result = fn(_db["projects"][project_id])
        _save()
        return result
