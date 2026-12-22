# ADR-0050 — Modo local estable y entrega recuperable de GitHub

- Fecha: 2026-12-21
- Estado: corrección local implementada y probada, revisión pendiente.

## Fallo y causa

Tras ADR-0049, el propietario informó que GitHub confirmaba la autorización
y OpenMeld volvía a pedir inicio de sesión. En el servidor de desarrollo real
(Windows, Uvicorn directo, host predeterminado de loopback, sin OPENFORGE_LOCAL
en la configuración) la base SQLite no recibía los intentos. Se encontró
`os.environ.setdefault("OPENFORGE_LOCAL", "1")` dentro de `conexiones._local`:
una petición posterior de IA podía cambiar el proceso de RAM a DPAPI/SQLite
después de autenticarse; el mismo cookie dejaba de encontrar su sesión.
Las pruebas anteriores iniciaban explícitamente en modo local, por lo que
no reproducían esta configuración de arranque.

## Decisión

- Resolver el modo **antes de importar** los módulos de datos, auth y IA.
  `modo_arranque.configurar` reconoce Uvicorn directo en Windows con bind
  loopback (incluido el valor por defecto); respeta una configuración explícita
  y no deriva el modo de datos de una petición HTTP. Un bind no local no
  habilita el modo local. Los lanzadores de escritorio y desarrollo mantienen
  su configuración explícita. Se preservan las rutas de bases de datos
  preexistentes en desarrollo directo, sin migración.
- `github_sesiones.persistente` fija la elección del almacén al primer uso:
  nunca mueve una sesión activa de memoria a SQLite ni degrada el cifrado
  silenciosamente. Las rutas de IA validan el modo de arranque y loopback sin
  mutar variables de entorno.
- Persistir el intento de OAuth antes de mostrar el código. La cookie temporal
  HttpOnly de proceso se vincula a un identificador aleatorio de OpenMeld;
  el código de dispositivo de GitHub y, si se concede, el token permanecen
  cifrados en SQLite hasta confirmar el perfil. La sesión y el intento
  completado se guardan en la misma transacción, sin duplicar el token.
  `/pending` permite recuperar un intento tras recarga; `/poll` puede
  reemitir la misma cookie de sesión si se interrumpió la entrega. No se
  reemite después de que se elimina la sesión. Error temporal y perfil
  pendiente ocasionan reintentos, no nuevas autorizaciones; los errores
  definitivos tienen mensajes específicos. El frontend verifica `/me`
  antes de mostrar la cuenta y cancela el sondeo al salir de la pantalla.
- Telemetría local acotada sin credenciales, códigos, identidades ni perfiles:
  `github-auth.log` solo contiene transiciones y estados HTTP en el mismo
  directorio privado de SQLite. `/me` indica el modo de persistencia, sin
  incluir rutas ni tokens.

## Evidencia

- Servidor real antes: GitHub respondió inicio y autorización pendiente, pero
  no existía tabla de intentos ni eventos en SQLite. Tras fijar el arranque:
  `/api/auth/github/me` respondió `persistencia=cifrada`; Chromium aislado
  contra el Vite y GitHub reales confirmó `start=200`, recuperación del
  intento, `poll=200` pendiente, fila de intento SQLite y registro diagnóstico.
  Se eliminó solo el intento de ese navegador de prueba.
- `backend/tests/test_github_persistencia_servidor_real.py` exit 0:
  dos procesos Uvicorn reales independientes, Chromium con perfil persistente
  aislado cerrado y reabierto, SQLite/DPAPI real, OAuth HTTP controlado.
  Login, recarga, consulta IA, reinicio completo y sesión restaurada sin nuevo
  login; registro único, sin token en claro, logout borra el registro.
  El primer intento funcional también superó las comprobaciones, pero la
  limpieza del archivo temporal falló por conexión SQLite de la prueba no
  cerrada; se corrigió y se repitió satisfactoriamente.
- `test_github_entrega_recuperable.py`, `test_github_sesion_persistente.py`,
  `test_cli_reutilizacion_poslogin.py`, `test_prueba_conexion.py`: exit 0.
  Fallo de perfil tras token recibido, recuperación, reemisión sin segundo
  intercambio, rechazo de otro navegador, revocación, cierre y cifrado.
- `frontend/tests/github_autorizacion_recuperable_smoke.py` exit 0:
  flujo de browser real con OAuth controlado, interruptor 503, recarga,
  entrega sin cookie, recuperación y confirmación de sesión.
  `ia_autodeteccion_sesion_smoke.py` nueve casos exit 0; build exit 0 con
  advertencia previa de tamaño del bundle, compileall exit 0.

## Alcance y límites

Windows local, mismo host y perfil del navegador, TTL de sesión 30 días.
El propietario informó que su cuenta volvió a aparecer tras la corrección;
la prueba del token interactivo real no se considera confirmada por el
almacén inspeccionado (no se leyeron ni se modificaron sus credenciales).
Las pruebas de reinicio son de integración real con un proveedor OAuth
controlado, no inferencia ni autorización comercial. No se modificaron
proyectos ni se hicieron commits o desplegues.
