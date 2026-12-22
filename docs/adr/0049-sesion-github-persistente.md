# ADR-0049 — Sesión GitHub persistente en Windows local

- Fecha: 2026-12-21
- Estado: implementación aprobada por el propietario; revisión de equipo pendiente.

## Contexto y decisión

La cookie de GitHub duraba 30 días, pero el token, la identidad y el vencimiento
solo vivían en un diccionario RAM. Al recargar Uvicorn o cerrar OpenMeld,
`/api/auth/github/me` volvía a indicar no autenticado aunque la cookie existiera.
Se reprodujo antes del cambio limpiando el diccionario y conservando la cookie.

Usar SQLite de la biblioteca estándar de Python, sin un servicio de base de datos
ni dependencias nuevas, y la bóveda DPAPI Windows ya presente en OpenMeld.
En Windows local (`OPENFORGE_LOCAL=1`), la ruta predeterminada es
`~/.openmeld/credenciales/github-sessions.sqlite3`; respeta
`OPENFORGE_CREDENTIAL_DIR` y una ruta explícita
`OPENMELD_GITHUB_SESSION_DB` para entornos aislados. El registro incluye
hash SHA-256 del ID aleatorio de sesión y de la identidad, vencimiento y un BLOB
cifrado con DPAPI del usuario de Windows (token, identidad y perfil, enlazados
al hash de sesión). No se escribe el token ni el ID de cookie en claro. La
cookie HttpOnly, SameSite=Lax, host-only y Secure en HTTPS conserva el TTL
existente de 30 días. Se confirma la escritura antes de emitir la cookie.
Se mantiene la consulta por identidad para los proyectos y la IA de ADR-0048.
Cerrar sesión elimina el registro actual y la cookie, sin desconectar las
cuentas nativas de Codex o Antigravity ni borrar proyectos.

`/me` recupera el registro desde SQLite aun después de reiniciar; en Windows
local comprueba GitHub al recuperar y tras vencer la caché de comprobación de
cinco minutos cuando se consulta de nuevo. HTTP 401 o una identidad distinta
invalidan esa sesión; una indisponibilidad temporal no es un cierre de sesión.
Si el almacenamiento cifrado falla, retorna 503 en lugar de fingir una sesión
perdida o guardar credenciales sin protección. Inicio solo desbloquea tras
confirmación de `/me`; reintenta errores transitorios, conserva la última
identidad conocida y el encabezado solo confirma logout tras éxito. Se vuelve
a usar el descubrimiento automático de IA existente al restaurar el login.

## Alternativas y límites

- Desactivar `--reload`: solo oculta el problema y no conserva la sesión tras
  cerrar la aplicación.
- SQLite con token legible o localStorage: descartados por exposición de credenciales.
- Almacén cloud o multiplataforma: proyecto futuro; sin DPAPI local disponible
  se conserva el comportamiento en RAM. No se introduce persistencia insegura.
- Las sesiones previas al cambio eran solo RAM: hace falta autorizar una vez
  con esta versión. La recuperación exige el mismo usuario de Windows,
  perfil de navegador y host (localhost y 127.0.0.1 son distintos), con
  cookie vigente no eliminada. La revocación externa se identifica durante
  comprobaciones o al usar GitHub; un fallo de red no prueba revocación.
  No se ha realizado un OAuth interactivo con la cuenta real del propietario.
  La sesión de autorización pendiente (device code) sigue siendo efímera.

## Evidencia local

- `backend/.venv/Scripts/python.exe backend/tests/test_github_sesion_persistente.py`
  exit 0: SQLite temporal, DPAPI real de Windows, transportes GitHub de prueba
  sin red, proceso Python independiente con la misma cookie, token/identidad
  recuperados, token y cookie ausentes en claro en SQLite, cuenta ajena y
  cookie falsa rechazadas, error transitorio y fallo de almacenamiento,
  caducidad, revocación HTTP 401 y logout/replay.
- `test_cli_reutilizacion_poslogin.py`, `test_prueba_conexion.py`,
  `test_boveda.py` y `test_github_ia_sesion.py`: exit 0.
  Los fixtures ahora emplean el almacén real aislado. No se repitió inferencia
  de pago: las pruebas reales de Codex y Antigravity se registraron en ADR-0048.
- `npm run build`: exit 0 (advertencia de tamaño de bundle preexistente).
  `frontend/tests/ia_autodeteccion_sesion_smoke.py`: exit 0, nueve casos
  de navegador escritorio/móvil, incluidos reload autenticado y auto-detección,
  error 503/reintento sin logout, cierre fallido seguido de cierre exitoso.
  GitHub y proveedores están simulados explícitamente en esta prueba.
- `compileall`, `git diff --check`: exit 0 (advertencias CRLF de Git).
  El API activo por localhost:5173 devolvió HTTP 200, Cache-Control: no-store,
  sin utilizar una cookie real. El patrón SQLite está ignorado en git.
