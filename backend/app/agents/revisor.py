"""Agente Revisor: decide qué piezas se pueden usar según su licencia.

Reglas deterministas (no las decide el modelo): así el resultado es explicable y no se inventa.
La invitación se publica en internet, por eso las licencias de red (AGPL) se excluyen.
"""

PERMISIVAS = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense", "CC0-1.0"}
COPYLEFT_DEBIL = {"MPL-2.0", "LGPL-2.1", "LGPL-3.0", "EPL-2.0"}


def revisar(modulo: dict) -> dict:
    lic = modulo.get("licencia") or "NOASSERTION"
    if lic in PERMISIVAS:
        veredicto, razon = "aprobada", f"{lic} es permisiva: se puede usar y vender, conservando el aviso de autor."
    elif lic in COPYLEFT_DEBIL:
        veredicto, razon = "con_aviso", (
            f"{lic} permite usarla, pero si se modifica esa pieza hay que publicar sus cambios."
        )
    elif lic.startswith("AGPL"):
        veredicto, razon = "excluida", (
            f"{lic}: al publicar en internet habría que ofrecer el código fuente completo. "
            "Se excluye de la invitación; queda como opción para uso personal en un servidor propio."
        )
    elif lic.startswith("GPL"):
        veredicto, razon = "excluida", f"{lic}: obliga a liberar el producto completo bajo GPL. Se excluye."
    else:
        veredicto, razon = "excluida", "Licencia desconocida o ausente: sin permiso claro no se usa."
    return {**modulo, "veredicto": veredicto, "razon": razon}
