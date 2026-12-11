"""Orquestador del motor: corre los agentes en dos fases, con el usuario aprobando en medio.

Fase 1 · explorar: Intérprete → Buscador → Revisor. Se detiene en `esperando_aprobacion` y muestra
          las piezas candidatas con su licencia y el veredicto del Revisor.
          El usuario elige cuáles usar (las excluidas no se pueden elegir).
Fase 2 · armar:    Diseñador → Ensamblador → Publicador → Verificador → `listo`, con la URL publicada
          y el .zip del proyecto.

Cada paso deja un evento que la web muestra en vivo. Todo el uso del modelo cuenta contra el
presupuesto de tokens del proyecto.
"""
import io
import secrets
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from .. import store
from . import ensamblador, github, llm, revisor, verificador
from .registro import KITS, elegir_kit, kit_por_id

ENTREGAS = store.DATA_FILE.parent / "entregas"


def ruta_entrega(pid: str) -> Path:
    return ENTREGAS / f"{pid}.zip"


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _evento(pid: str, agente: str, estado: str, mensaje: str, datos: dict | None = None) -> None:
    await store.add_event(pid, {"t": _ahora(), "agente": agente, "estado": estado,
                                "mensaje": mensaje, "datos": datos})


def _ficha(p: dict) -> dict:
    """Lo que la web muestra de cada pieza."""
    return {k: p.get(k) for k in ("id", "nombre", "repo", "licencia", "estrellas", "ultimo_cambio", "fuente",
                                  "que_hace", "recomendada", "pedida", "veredicto", "razon")}


async def explorar(pid: str) -> None:
    project = store.get_project(pid)
    descripcion, modo = project["descripcion"], project.get("modo", "comercial")
    uso = project.get("uso") or llm.uso_nuevo()
    try:
        with llm.presupuesto(uso):
            # 1. Intérprete (elige el kit y entiende la descripción)
            await _evento(pid, "Intérprete", "trabajando", "Leyendo tu descripción…")
            kit, palabras = elegir_kit(descripcion)
            if kit is None:
                sabe = "; ".join(f"{k.nombre.lower()} ({k.que_arma})" for k in KITS)
                raise ValueError(f"Todavía no sé armar eso. Por ahora sé armar: {sabe}.")
            interp = await kit.interpretar(descripcion)
            await _evento(pid, "Intérprete", "listo",
                          f"{interp.resumen} · kit «{kit.nombre}»"
                          + ("" if interp.con_modelo else " (modo de prueba, sin modelo)"),
                          {"kit": kit.id, "por_que": palabras, "spec": interp.spec, "faltan": interp.faltan})

            # 2. Buscador
            await _evento(pid, "Buscador", "trabajando", "Buscando piezas de código abierto en GitHub…")
            busqueda = kit.buscar(interp.spec, descripcion)
            piezas = await github.consultar(busqueda.piezas)
            vivas = sum(p["fuente"] == "github" for p in piezas)
            await _evento(pid, "Buscador", "listo",
                          f"{busqueda.resumen} ({vivas} con datos vivos de GitHub)",
                          {"piezas": [_ficha(p) for p in piezas], "coincidencias": busqueda.extra.get("coincidencias")})

            # 3. Revisor
            await _evento(pid, "Revisor", "trabajando", f"Revisando licencias para uso {modo}…")
            revisadas = [revisor.revisar(p, modo) for p in piezas]
            excluidas = [p for p in revisadas if p["veredicto"] == "excluida"]
            await _evento(pid, "Revisor", "aviso" if excluidas else "listo",
                          f"{len(revisadas) - len(excluidas)} se pueden usar, {len(excluidas)} excluidas (uso {modo})",
                          {"piezas": [_ficha(p) for p in revisadas]})

        await store.update(pid, kit=kit.id, spec=interp.spec, faltan=interp.faltan, extra=busqueda.extra,
                           candidatas=revisadas, uso=uso, status="esperando_aprobacion")
        await _evento(pid, "Tú", "trabajando", "Elige qué piezas usar y toca «Aprobar y armar».")
    except Exception as exc:  # el error se muestra en la web en lugar de perderse
        await _evento(pid, "Orquestador", "error", f"Se detuvo: {exc}")
        await store.update(pid, status="error", uso=uso)


async def armar(pid: str, aprobados: list[str], public_url: str, api_url: str) -> None:
    project = store.get_project(pid)
    kit = kit_por_id(project["kit"])
    spec, extra, uso = project["spec"], project["extra"], project["uso"]
    candidatas = project["candidatas"]
    usadas = [p for p in candidatas if p["repo"] in aprobados and p["veredicto"] != "excluida"]
    descartadas = [p for p in candidatas if p not in usadas]
    try:
        with llm.presupuesto(uso):
            await _evento(pid, "Tú", "listo", f"Aprobaste {len(usadas)} piezas: "
                          + ", ".join(p["nombre"] for p in usadas),
                          {"aprobadas": [p["repo"] for p in usadas], "descartadas": [p["repo"] for p in descartadas]})

            # 4. Diseñador
            await _evento(pid, "Diseñador", "trabajando", "Escribiendo los textos y eligiendo colores…")
            diseno, resumen, _ = await kit.disenar(spec, extra)
            await _evento(pid, "Diseñador", "listo", resumen, {"diseno": diseno})

            # 5. Ensamblador
            await _evento(pid, "Ensamblador", "trabajando", "Uniendo las piezas aprobadas en tu proyecto…")
            base = kit.slug_base(spec)
            slug = f"{base}-{secrets.token_hex(2)}"
            while store.slug_taken(slug):
                slug = f"{base}-{secrets.token_hex(2)}"
            url = f"{public_url.rstrip('/')}{kit.ruta_publica(slug)}"
            producto = kit.producto(slug, spec, diseno, extra, usadas)
            textos = await github.textos_de_licencia([p["repo"] for p in usadas])
            zip_bytes, manifiesto = ensamblador.ensamblar(kit, producto, usadas, textos, api_url, url, uso)
            ENTREGAS.mkdir(parents=True, exist_ok=True)
            ruta_entrega(pid).write_bytes(zip_bytes)
            await _evento(pid, "Ensamblador", "listo",
                          f"Proyecto armado con {len(usadas)} piezas y sus licencias ({len(zip_bytes) // 1024} KB)",
                          {"archivos": zipfile_lista(zip_bytes), "manifiesto": manifiesto})

            # 6. Publicador
            await _evento(pid, "Publicador", "trabajando", "Publicando…")
            await store.update(pid, slug=slug, invitation=producto)
            await _evento(pid, "Publicador", "listo", f"Publicada en {url}", {"url": url, "slug": slug})

            # 7. Verificador
            await _evento(pid, "Verificador", "trabajando", "Comprobando que todo funciona…")
            pruebas = await verificador.verificar(api_url, kit.ruta_api(slug), slug, zip_bytes, usadas, descartadas)
            fallan = [p for p in pruebas if not p["ok"]]
            avisos = [f"Falta {c}: complétalo en el panel." for c in project.get("faltan", [])]
            if fallan and pruebas[0] in fallan:
                raise RuntimeError("la versión publicada no responde")
            await _evento(pid, "Verificador", "aviso" if (fallan or avisos) else "listo",
                          f"{len(pruebas) - len(fallan)} de {len(pruebas)} comprobaciones pasaron"
                          + (". " + " ".join(avisos) if avisos else ""),
                          {"pruebas": pruebas, "avisos": avisos})

        await store.update(pid, status="listo", url=url, verificacion=pruebas, uso=uso, manifiesto=manifiesto)
    except Exception as exc:
        await _evento(pid, "Orquestador", "error", f"Se detuvo: {exc}")
        await store.update(pid, status="error", uso=uso)


def zipfile_lista(zip_bytes: bytes) -> list[str]:
    nombres = zipfile.ZipFile(io.BytesIO(zip_bytes)).namelist()
    return [n.split("/", 1)[1] for n in nombres if not n.endswith("/")]
