import pytest

from app.herramientas.diagnostico_github import crear


def test_diagnostico_prioriza_repo_activo_con_senales():
    candidato = {
        "repo": "acme/consultora-rag",
        "descripcion": "RAG assistant for PDF documents with Python",
        "lenguaje": "Python",
        "temas": ["rag", "llm", "pdf"],
        "licencia": "MIT",
        "estrellas": 240,
        "ultimo_cambio": "2026-10-01",
        "tamano_kb": 480,
        "archivado": False,
    }
    resultado = crear(candidato, {
        "objetivo": "consultar informes PDF con RAG",
        "stack_requerido": ["Python", "RAG"],
        "funcionalidades": ["búsqueda documental"],
    })
    assert resultado["fuente"] == "github_metadata"
    assert resultado["recomendacion"] == "priorizar_inspeccion"
    assert resultado["puntuacion_preseleccion"] >= 60
    assert any(x["nombre"] == "Coincidencia temática" for x in resultado["evidencia"])


def test_diagnostico_no_confunde_indicios_con_prueba_y_marca_desconocidos():
    resultado = crear({
        "repo": "acme/legacy",
        "descripcion": "",
        "licencia": "NOASSERTION",
        "archivado": True,
        "ultimo_cambio": None,
    }, {"stack_requerido": ["Python"]})
    assert resultado["recomendacion"] == "descartar_por_metadatos"
    assert "repositorio_archivado" in resultado["bloqueos"]
    assert "licencia" in resultado["desconocido"]
    assert "no demuestra funcionalidad" in resultado["nota"]


def test_diagnostico_es_determinista_y_no_hace_red():
    candidato = {"repo": "acme/a", "licencia": "MIT", "estrellas": 10, "tamano_kb": 10}
    assert crear(candidato, {}) == crear(candidato, {})
