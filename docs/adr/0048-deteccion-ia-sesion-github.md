# ADR-0048 — Detección de IA después de autenticar OpenMeld

- Fecha: 2026-12-21
- Estado: propuesta implementada localmente, pendiente de revisión.

## Contexto

Inicio consultaba los tres métodos antes de terminar la verificación de GitHub. El selector, a su vez, solo consultaba LLM locales al abrir un diálogo. Dos inventarios independientes podían seleccionar un modelo y mostrar simultáneamente que no estaba disponible. La identidad lógica `github:<id>` tampoco era un nombre de directorio válido en Windows ni cumplía la expresión regular histórica de la sesión.

## Decisión

- Una sola fuente de descubrimiento en `ConectarIA`, habilitada tras conocer la sesión actual. Inicio usa el estado real del selector para habilitar búsqueda. Al cambiar la cuenta se descarta la selección anterior y se consulta de nuevo.
- Prioridad automática: modelo local disponible (primero uno cargado), CLI autorizada compatible con modelo no bloqueado, API guardada con modelo. Las elecciones explícitas del usuario prevalecen y no se cambia automáticamente el motor de un proyecto existente.
- Descubrimiento no ejecuta inferencia ni solicita credenciales, ni instala o arranca aplicaciones sin acción. La prueba real es voluntaria y puede consumir cuota. API nueva se prueba al conectar. La autorización CLI emplea la herramienta oficial.
- Configuración con tres métodos, estado y botón de comprobación comunes. Para motores locales instalados apagados existe una acción explícita de inicio, fija a loopback, con tiempo de espera acotado y sin heredar las claves de IA del backend. Las cuentas CLI compartidas se gestionan en la herramienta oficial; no se ofrece una falsa desconexión.
- Mantener `github:<id>` como identidad lógica para proyectos y token de GitHub. Mapearla a `github/<id numérico>` en directorios de sesión y bóveda; no aceptar esa identidad desde el header arbitrario X-Sesion. No probar ni recuperar claves de directorios de otros usuarios. Las claves anteriores a esta identidad se vuelven a conectar explícitamente; no se eliminan ni migran automáticamente.

## Alternativas descartadas

- Mantener dos inventarios o una reparación oculta: permite estados contradictorios.
- Probar una respuesta de cada proveedor en cada login: consume cuota, no es necesario para detectar una conexión.
- Reutilizar la primera clave hallada en cualquier carpeta: puede cruzar cuentas y resucitar una clave desconectada.

## Experiencia esperada

1. Entra con GitHub (si está configurado); la detección se ejecuta sola.
2. Si hay una IA disponible, su modelo aparece debajo de la idea. Elige otra desde el selector o abre Configurar IA.
3. IA local: modelos disponibles de Ollama y LM Studio. Inicia el servidor de un motor instalado si está apagado, o abre la aplicación oficial.
4. CLI: diferencia instalación, autorización y disponibilidad; selecciona el modelo del catálogo de la CLI.
5. API key: elige proveedor; pega la clave, consulta modelos o introduce el identificador, elige el modelo y pulsa Conectar y comprobar. Recordar usa DPAPI Windows si está disponible.
6. Probar conexión comprueba respuesta real; si falla, no se inicia la búsqueda hasta reintentar correctamente o cambiar de modelo.

## Evidencias

- PC del usuario: LM Studio activo con Qwen 7B cargado, Qwen 3B y Gemma 4 E4B disponibles. POST real a /api/conexiones/local-lmstudio/probar devolvió ok=true para qwen2.5-coder-7b-instruct (95 tokens de entrada y 6 de salida). Sin consumo de API comercial.
- Antigravity detectada y autorizada; catálogo real listado con 8 modelos no bloqueados, modelo actual gemini-helium-high. Codex instalado no conectado; Claude Code y OpenCode instalados pero no disponibles según adaptadores. No se ejecutó inferencia CLI.
- Backend: test_github_ia_sesion.py, test_boveda.py, test_llm_locales.py y test_prueba_conexion.py pasaron; las pruebas de transporte API/CLI utilizan fixtures sin claves reales. Prueba de activación con subprocess simulado.
- Frontend: npm run build pasó (advertencia de tamaño de bundle de Vite); ia_autodeteccion_sesion_smoke.py pasó para 1440 y 390 px en modo local, CLI, API guardada, sin conexión, servidor apagado y configuración de una API key nueva (catálogo, selección, comprobación y ausencia de clave en localStorage). OAuth se simula para comprobar el cambio de sesión sin crear cuentas ni consumir cuota.
- Revisión posterior de Codex: `codex login status` devolvió «Logged in using ChatGPT». PATH confirma instalación; la sesión nativa se detecta por separado. Cuando ya está iniciada pero no vinculada a OpenMeld, aparece «Usar cuenta del equipo». POST iniciar con solo_nativa=true comprueba y vincula explícitamente sin abrir un nuevo login; si desaparece la sesión o falla su comprobación, informa el error. Desvincular revoca únicamente el acceso de OpenMeld, no cierra ChatGPT en Codex.
- Pendiente: OAuth real del usuario, inferencia real con una API key comercial y activación física de un servidor detenido. El backend en ejecución puede requerir reinicio para cargar cambios. No se realizó commit ni despliegue.

## Ampliación aprobada por el usuario: reutilización automática de CLI nativas

Al iniciar sesión en el OpenMeld local, POST /api/conexiones/reutilizar-locales usa únicamente la identidad GitHub autenticada y el límite loopback. Codex y Antigravity comprueban/vinculan la cuenta nativa ya autorizada mediante sus herramientas oficiales, sin iniciar login adicional ni inferencia. Un fallo se aísla por proveedor. Se mantiene el vínculo de identidad y no se cambia silenciosamente una cuenta ya fijada. Desvincular persiste la exclusión automática por cuenta y proveedor en SQLite, incluso si se limpian los HOME temporales; una acción explícita vuelve a habilitarla. No se importan claves de otros usuarios. Inicio espera esta preparación antes del inventario CLI; IA local y API conservan sus consultas independientes.

**Validación real (21 dic 2026):** `backend/.venv/Scripts/python.exe backend/tests/qa_cli_autodeteccion_real.py --real` terminó exit 0. TestClient con identidad GitHub de prueba y credenciales nativas reales del equipo, HOME y datos de OpenMeld aislados. POST de reutilización HTTP 200, ambas CLI conectadas, modelos Codex 9 y Antigravity 8. POST probar Codex gpt-6.3-astra HTTP 200 ok=true; Antigravity gemini-helium-high HTTP 200 ok=true (uso informado por el adaptador 15367 entrada, 341 salida; una llamada breve de prueba). Nuevo cookie de la misma identidad GitHub: ambas conexiones reutilizadas HTTP 200. El primer intento con Python global no tenía winpty; el intérprete de desarrollo correcto sí y superó la prueba. No se ejecutó otro login, proyecto ni despliegue.

Pruebas controladas: test_cli_reutilizacion_poslogin.py (cookie y origen, exclusión persistente, reactivación explícita y fallo aislado), test_codex_login_local.py, test_antigravity_local.py exit 0; npm run build y ia_autodeteccion_sesion_smoke.py exit 0, incluido auto-native-cli y cierre/reentrada. OAuth interactivo real del propietario sigue pendiente: el flujo de sesión se comprobó con cookies de prueba, el transporte y las inferencias CLI sí fueron reales.
