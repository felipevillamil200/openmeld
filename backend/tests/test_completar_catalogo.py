import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from contextlib import nullcontext
from unittest.mock import AsyncMock, patch

from app import orquestador as o
from app.agentes import ampliacion


def test_completar_catalogo():
    for modo, recupera in (("completar_pendientes", True), ("completar_pendientes", False),
                           ("solo_calificar", True), ("solo_verificar", True), ("solo_verificar", False)):
        c = dict(repo="org/demo", commit="a"*40, seguridad={"estado":"pendiente"})
        p = dict(uso={}, categoria=next(iter(o.categorias.CATEGORIAS)),
                 candidatos=[c], proteccion_fuentes=[c.copy()])

        async def guardar(pid, fn):
            fn(p)

        async def actualizar(pid, **campos):
            p.update(campos)
            return p

        async def verificar(*args, **kwargs):
            if recupera and revision.await_count == 2:
                return {}, {"candidatos":[dict(p["candidatos"][0], seguridad={"estado":"sin_hallazgos"})]}

        nota = {"estado":"evaluada", "puntos":80}
        with (patch.object(o.store, "get_project", return_value=p),
              patch.object(o.store, "mutate", guardar),
              patch.object(o.store, "update", actualizar),
              patch.object(o.ia, "conexion", return_value=nullcontext()),
              patch.object(o.ia, "presupuesto", return_value=nullcontext()),
              patch.object(o, "_evento", AsyncMock()),
              patch("app.auditoria_evidencias.cierre_verificador", return_value={}),
              patch("asyncio.sleep", AsyncMock()),
              patch.object(ampliacion, "verificar", AsyncMock(side_effect=verificar)) as revision,
              patch.object(ampliacion, "evaluar_pieza", AsyncMock(return_value=(
                  {"candidatos":[dict(c, calificacion=nota)]}, "ok"))) as evaluar):
            asyncio.run(o.ampliar_ensamblaje("demo", **{modo: True}))
        assert p["status"] == "esperando_aprobacion"
        mensaje = p["resultado_ampliacion"]["mensaje"]
        if modo == "solo_calificar":
            assert evaluar.await_count == 1 and revision.await_count == 0
            assert p["candidatos"][0]["seguridad"]["estado"] == "pendiente"
            assert "100 %" in mensaje
        elif modo == "solo_verificar":
            assert evaluar.await_count == 0 and revision.await_count == 2
            assert "calificacion" not in p["candidatos"][0]
            assert ("100 %" if recupera else "sin avance") in mensaje
        else:
            assert evaluar.await_count == 1
            assert revision.await_count == (2 if recupera else 3)
            assert ("completado" if recupera else "sin avance") in mensaje


if __name__ == '__main__':
    test_completar_catalogo()
