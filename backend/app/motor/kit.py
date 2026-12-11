"""Qué es un kit y cómo elige el motor cuál usar.

El motor (este paquete) no sabe nada de invitaciones, restaurantes ni tiendas: solo orquesta agentes.
Cada tipo de producto es un **kit** en `app/kits/<id>/` que aporta:

- un catálogo curado de piezas de código abierto, cada una con su repo de GitHub y su **conector**
  (el archivo que la integra al producto) y su paquete npm, si tiene;
- cómo entender la descripción (Intérprete), cómo elegir piezas (Buscador) y cómo escribir textos
  (Diseñador);
- la plantilla del proyecto que el Ensamblador arma con las piezas aprobadas.

Para agregar un producto nuevo se crea otra carpeta de kit y se registra en `KITS`; el motor no cambia.
"""
import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Interpretacion:
    spec: dict  # lo que el kit entendió, serializable
    resumen: str  # una línea para la web
    faltan: list[str] = field(default_factory=list)
    con_modelo: bool = False


@dataclass
class Busqueda:
    piezas: list[dict]  # candidatas del catálogo (sin datos de GitHub todavía)
    extra: dict  # lo que el kit necesite después (p. ej. la plantilla visual elegida)
    resumen: str


class Kit:
    id: str = ""
    nombre: str = ""
    que_arma: str = ""  # frase para el usuario: «una invitación con confirmaciones…»
    palabras: list[str] = []  # para que el enrutador sepa cuándo usar este kit
    carpeta: Path

    @property
    def catalogo(self) -> dict:
        return json.loads((self.carpeta / "catalogo.json").read_text(encoding="utf-8"))

    @property
    def plantilla(self) -> Path:
        return self.carpeta / "plantilla"

    def pieza(self, pid: str) -> dict | None:
        return next((p for p in self.catalogo["piezas"] if p["id"] == pid), None)

    # --- lo que cada kit implementa ---------------------------------------------------------------
    async def interpretar(self, descripcion: str) -> Interpretacion: ...

    def buscar(self, spec: dict, descripcion: str) -> Busqueda: ...

    async def disenar(self, spec: dict, extra: dict) -> tuple[dict, str, bool]:
        """Devuelve (diseño serializable, resumen, si usó el modelo)."""
        ...

    def slug_base(self, spec: dict) -> str: ...

    def producto(self, slug: str, spec: dict, diseno: dict, extra: dict, piezas: list[dict]) -> dict:
        """Lo que la versión publicada sirve en su URL."""
        ...

    def ruta_publica(self, slug: str) -> str:
        """Ruta de la web donde vive el producto publicado."""
        ...

    def ruta_api(self, slug: str) -> str:
        """Ruta de la API que el Verificador consulta para comprobar la publicación."""
        ...

    def archivos_base(self, producto: dict, api_url: str) -> dict[str, str]:
        """Archivos del proyecto entregable con los datos del cliente ya puestos."""
        ...
