"""GitHub auth storage never uses the colon in the authenticated identity as a Windows path."""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.ia import sesiones, boveda

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    with patch.object(sesiones, "RAIZ", root / "sessions"), patch.object(boveda, "carpeta", return_value=root / "vault"):
        first = sesiones.home("github:123456", "codex")
        second = sesiones.home("github:123457", "codex")
        legacy = sesiones.home("test_session_123456789", "codex")
        assert first == root / "sessions" / "github" / "123456" / "codex"
        assert first != second and first != legacy
        assert sesiones.contar_sesiones() == 3
        assert boveda._ruta("github:123456", "openai") == root / "vault" / "github" / "123456" / "openai.dpapi"
        assert boveda._ruta("github:123456", "openai") != boveda._ruta("github:123457", "openai")
        for malformed in ("github:../../etc", "github:abc", "github:", "github:123456"):
            try:
                sesiones.validar_id(malformed)
            except ValueError:
                pass
            else:
                raise AssertionError("Untrusted browser session accepted")
        sesiones.borrar("github:123456", "codex")
        assert not first.exists() and second.exists() and legacy.exists()
        assert sesiones.contar_sesiones() == 2

    with patch.object(boveda, "carpeta", return_value=root / "vault"), patch.object(boveda, "disponible", return_value=True), patch.object(boveda, "_dpapi", side_effect=lambda data, _: data):
        # Fixtures only, no actual API tokens or DPAPI on disk.
        boveda.guardar("github:123456", "openai", "fixture-model", "fixture-key")
        assert boveda.leer("github:123456", "openai")["modelo"] == "fixture-model"
        assert boveda.leer("github:123457", "openai") is None
        assert boveda.leer("test_session_123456789", "openai") is None
        boveda.borrar("github:123456", "openai")
        assert boveda.leer("github:123456", "openai") is None
print("GitHub storage: Windows-safe paths, account isolation and disconnect OK")
