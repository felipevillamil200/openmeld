"""Reglas de licencias: decide qué repositorios se pueden usar según su licencia y el uso que se les dará.

Reglas deterministas (no las decide el modelo): así el resultado es explicable y no se inventa.

- Uso comercial (por defecto): solo licencias permisivas o copyleft débil. GPL y AGPL se excluyen
  porque obligarían a liberar el producto completo (AGPL, incluso solo por publicarlo en internet).
- Uso personal: GPL y AGPL pasan con aviso, porque no se vende ni se distribuye el producto.
- Licencia desconocida o ausente: siempre se excluye; sin permiso claro no se usa.
"""

PERMISIVAS = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense", "CC0-1.0"}
COPYLEFT_DEBIL = {"MPL-2.0", "LGPL-2.1", "LGPL-3.0", "EPL-2.0"}


def revisar(modulo: dict, modo: str = "comercial") -> dict:
    lic = modulo.get("licencia") or "NOASSERTION"
    fuerte = lic.startswith("AGPL") or lic.startswith("GPL")
    if lic in PERMISIVAS:
        veredicto, razon = "aprobada", f"{lic} es permisiva: se puede usar y vender, conservando el aviso de autor."
    elif lic in COPYLEFT_DEBIL:
        veredicto, razon = "con_aviso", (
            f"{lic} permite usarla, pero si se modifica esa pieza hay que publicar sus cambios."
        )
    elif fuerte and modo == "personal":
        veredicto, razon = "con_aviso", (
            f"{lic}: para uso personal sí se puede. Si un día lo vendes o lo publicas como servicio, "
            "tendrías que liberar el código completo."
        )
    elif lic.startswith("AGPL"):
        veredicto, razon = "excluida", (
            f"{lic}: al publicar en internet habría que ofrecer el código fuente completo, y eso impide "
            "venderlo. Se excluye en uso comercial; en uso personal sí se permite."
        )
    elif lic.startswith("GPL"):
        veredicto, razon = "excluida", (
            f"{lic}: obliga a liberar el producto completo bajo GPL. Se excluye en uso comercial."
        )
    else:
        veredicto, razon = "excluida", "Licencia desconocida o ausente: sin permiso claro no se usa."
    return {**modulo, "veredicto": veredicto, "razon": razon}
