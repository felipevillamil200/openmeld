"""Agente Entrevistador: entiende el negocio, hace preguntas y escribe los requisitos estructurados."""
import re

from pydantic import BaseModel, Field

from .. import ia


class Pregunta(BaseModel):
    id: str = Field(description="identificador corto en snake_case")
    pregunta: str
    ejemplo: str = Field(description="una respuesta de ejemplo breve")


class Entrevista(BaseModel):
    resumen: str = Field(description="una frase: qué entendiste del negocio")
    preguntas: list[Pregunta] = Field(description="de 3 a 5 preguntas, solo lo que falta saber")


class Textos(BaseModel):
    eslogan: str
    titular_portada: str
    subtitulo_portada: str
    boton_portada: str


class Requisitos(BaseModel):
    nombre_negocio: str
    tipo: str = Field(description="p. ej. tienda en línea de artículos deportivos")
    productos: list[str] = Field(description="categorías o productos principales")
    publico: str
    colores: list[str] = Field(description="colores de marca en hexadecimal, p. ej. #0a7cff")
    tono: str = Field(description="estilo de comunicación")
    idioma: str
    funcionalidades: list[str]
    textos: Textos
    fuera_de_alcance: list[str] = Field(description="lo que pidió pero no entra en este MVP")


SISTEMA = (
    "Eres el Entrevistador de OpenForge, un constructor de aplicaciones que adapta proyectos open source "
    "completos. Hablas español claro con dueños de pequeños negocios, sin tecnicismos."
)

PREGUNTAS_BASE = [
    Pregunta(id="nombre", pregunta="¿Cómo se llama tu tienda?", ejemplo="SportZone"),
    Pregunta(id="productos", pregunta="¿Qué vendes? Menciona tus categorías principales.",
             ejemplo="Tenis, balones, ropa deportiva"),
    Pregunta(id="estilo", pregunta="¿Qué colores o estilo quieres?", ejemplo="Azul eléctrico y negro, moderno"),
    Pregunta(id="publico", pregunta="¿A quién le vendes?", ejemplo="Jóvenes que entrenan en Guadalajara"),
]

COLORES = {"azul": "#1463ff", "rojo": "#e53935", "verde": "#18a558", "negro": "#111111", "blanco": "#ffffff",
           "naranja": "#ff7a00", "amarillo": "#ffc400", "morado": "#7b3fe4", "rosa": "#ff4f8b",
           "gris": "#6b7280", "dorado": "#c9a227", "cafe": "#7a4b2a", "café": "#7a4b2a"}


async def entrevistar(descripcion: str, categoria: dict) -> tuple[Entrevista, bool]:
    prompt = (
        f"El usuario quiere {categoria['que_arma']}. Describió:\n<descripcion>{descripcion}</descripcion>\n\n"
        "Escribe un resumen de una frase y de 3 a 5 preguntas para conocer lo que falta: nombre del "
        "negocio, productos, estilo y colores, público, y funciones necesarias. No preguntes lo que ya dijo."
    )
    try:
        return await ia.estructurado("entrevista", SISTEMA, prompt, Entrevista, max_tokens=1500), True
    except ia.IANoDisponible:
        return Entrevista(resumen=f"Quieres {categoria['que_arma']}.", preguntas=PREGUNTAS_BASE), False


def _respaldo(descripcion: str, respuestas: dict[str, str], categoria: dict) -> Requisitos:
    texto = " ".join([descripcion, *respuestas.values()])
    nombre = respuestas.get("nombre") or ""
    if not nombre:
        m = re.search(r"(?:llamad[ao]|se llama|nombre(?: es)?)\s+[«\"']?([A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ&\- ]{1,30})",
                      descripcion)
        nombre = m.group(1).strip() if m else "Mi Tienda"
    productos = [p.strip() for p in re.split(r",| y ", respuestas.get("productos", "")) if p.strip()] or ["Productos"]
    colores = [hexa for palabra, hexa in COLORES.items() if palabra in texto.lower()][:3] or ["#1463ff", "#111111"]
    return Requisitos(
        nombre_negocio=nombre[:40],
        tipo=categoria["que_arma"],
        productos=productos[:8],
        publico=respuestas.get("publico") or "Clientes en línea",
        colores=colores,
        tono="cercano y claro",
        idioma="español",
        funcionalidades=["catálogo de productos", "búsqueda", "carrito de compras", "página de cada producto"],
        textos=Textos(
            eslogan=f"{nombre}: lo mejor en {productos[0].lower()}",
            titular_portada=f"Bienvenido a {nombre}",
            subtitulo_portada=f"{', '.join(productos[:3])} y más, con envío a todo el país",
            boton_portada="Ver productos",
        ),
        fuera_de_alcance=list(categoria.get("fuera_de_alcance", [])),
    )


async def requisitos(descripcion: str, respuestas: dict[str, str], categoria: dict) -> tuple[Requisitos, bool]:
    lineas = "\n".join(f"- {k}: {v}" for k, v in respuestas.items())
    prompt = (
        f"Descripción del usuario:\n<descripcion>{descripcion}</descripcion>\n\nRespuestas a la entrevista:\n"
        f"<respuestas>\n{lineas}\n</respuestas>\n\n"
        f"Escribe los requisitos estructurados de {categoria['que_arma']}. Los textos van en el idioma del "
        "usuario y deben sonar reales para el negocio. Pon en fuera_de_alcance lo pedido que no entra en el "
        f"MVP: {', '.join(categoria.get('fuera_de_alcance', []))}."
    )
    try:
        return await ia.estructurado("entrevista", SISTEMA, prompt, Requisitos, max_tokens=2000), True
    except ia.IANoDisponible:
        return _respaldo(descripcion, respuestas, categoria), False
