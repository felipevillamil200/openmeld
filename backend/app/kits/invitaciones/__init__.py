"""Kit «Invitaciones»: invitación interactiva con confirmación de asistencia y recordatorios."""
import json
import re
import unicodedata
from pathlib import Path

from ...motor.kit import Busqueda, Interpretacion, Kit
from . import disenador, interprete
from .modelos import EventSpec

CARPETA = Path(__file__).resolve().parent


class Invitaciones(Kit):
    id = "invitaciones"
    nombre = "Invitaciones"
    que_arma = "una invitación interactiva con confirmación de asistencia y recordatorios por WhatsApp"
    palabras = ["invitación", "invitacion", "invitar", "boda", "xv", "quince", "cumpleaños", "cumple",
                "bautizo", "fiesta", "evento", "celebra", "aniversario", "graduación", "graduacion",
                "baby shower", "comunión", "comunion", "posada", "despedida"]
    carpeta = CARPETA

    async def interpretar(self, descripcion: str) -> Interpretacion:
        spec, con_modelo = await interprete.run(descripcion)
        faltan = [c for c in ("fecha", "hora", "lugar") if not getattr(spec, c)]
        quien = " y ".join(spec.festejados) or "—"
        return Interpretacion(spec=spec.model_dump(), resumen=f"Entendí: {spec.tipo_evento} de {quien}",
                              faltan=faltan, con_modelo=con_modelo)

    def buscar(self, spec: dict, descripcion: str) -> Busqueda:
        catalogo = self.catalogo
        texto = " ".join([descripcion, spec["tema"], spec["tipo_evento"], *spec["colores"]]).lower()
        puntuadas = sorted(
            ((sum(w in texto for w in p["palabras"]), p) for p in catalogo["plantillas"]),
            key=lambda x: x[0], reverse=True,
        )
        plantilla = puntuadas[0][1]
        por_que = [w for w in plantilla["palabras"] if w in texto]
        piezas = []
        for p in catalogo["piezas"]:
            pedida = any(w in descripcion.lower() for w in p.get("palabras", []))
            if p["id"] == "album_fotos":
                pedida = pedida or spec.get("pide_fotos", False)
            if p.get("recomendada") or pedida:
                piezas.append({**p, "pedida": pedida})
        return Busqueda(piezas=piezas, extra={"plantilla": plantilla, "coincidencias": por_que},
                        resumen=f"Plantilla «{plantilla['nombre']}» y {len(piezas)} piezas candidatas")

    async def disenar(self, spec: dict, extra: dict) -> tuple[dict, str, bool]:
        textos, con_modelo = await disenador.run(EventSpec(**spec))
        return textos.model_dump(), f"«{textos.titulo}»", con_modelo

    def slug_base(self, spec: dict) -> str:
        base = "-".join([spec["tipo_evento"], *spec["festejados"]]) or "evento"
        base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode().lower()
        return re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:40] or "evento"

    def producto(self, slug: str, spec: dict, diseno: dict, extra: dict, piezas: list[dict]) -> dict:
        plantilla = extra["plantilla"]
        return {
            "slug": slug,
            "evento": spec,
            "textos": diseno,
            "plantilla": {k: plantilla[k] for k in ("id", "nombre", "colores", "modelo")},
            "modulos": [p["id"] for p in piezas],
            "creditos": [{"nombre": p["nombre"], "repo": p["repo"], "licencia": p["licencia"]} for p in piezas],
        }

    def ruta_publica(self, slug: str) -> str:
        return f"/i/{slug}"

    def ruta_api(self, slug: str) -> str:
        return f"/api/invitations/{slug}"

    def archivos_base(self, producto: dict, api_url: str) -> dict[str, str]:
        archivos = {}
        for f in self.plantilla.rglob("*"):
            rel = f.relative_to(self.plantilla).as_posix()
            if f.is_file() and not rel.startswith("src/conectores/"):
                archivos[rel] = f.read_text(encoding="utf-8")
        archivos["src/invitacion.json"] = json.dumps(producto, ensure_ascii=False, indent=2) + "\n"
        archivos["src/config.js"] = (
            "// Dirección de la API de OpenMeld que guarda las confirmaciones.\n"
            f"export const API = {json.dumps(api_url.rstrip('/'))};\n"
        )
        return archivos


KIT = Invitaciones()
