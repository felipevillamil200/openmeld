"""Registro de kits y enrutador: qué kit arma lo que el usuario describe."""
from .kit import Kit


def _registrar() -> list[Kit]:
    from ..kits.invitaciones import KIT as invitaciones

    return [invitaciones]


KITS: list[Kit] = _registrar()


def elegir_kit(descripcion: str) -> tuple[Kit | None, list[str]]:
    """Enrutador: el kit con más palabras en común con la descripción."""
    texto = descripcion.lower()
    puntuados = sorted(((sum(w in texto for w in k.palabras), k) for k in KITS), key=lambda x: x[0], reverse=True)
    puntos, kit = puntuados[0]
    if puntos == 0:
        return None, []
    return kit, [w for w in kit.palabras if w in texto]


def kit_por_id(kid: str) -> Kit:
    return next(k for k in KITS if k.id == kid)
