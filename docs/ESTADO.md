# Estado del esqueleto frente al plan maestro

Actualizado: vie 11 dic 2026. «Hecho» = probado de punta a punta en local (modo de prueba, GitHub real).

| Sección del plan | Estado | Dónde |
|---|---|---|
| Entrevista + requisitos estructurados | Hecho (con y sin modelo) | `agentes/entrevistador.py` |
| Búsqueda real en GitHub | Hecho | `agentes/investigador.py` |
| Evaluación (licencia, construcción, mantenimiento, tamaño, riesgos) | Hecho | `agentes/evaluador.py` |
| Aprobación del usuario | Hecho (excluidos → 422) | `main.py /approve` |
| Adaptación de un proyecto completo | Hecho, básico. Sin modelo solo cambia marca, título y titular; con Claude cambia textos y colores | `agentes/adaptador.py` |
| Construcción aislada | Hecho con proceso local; Docker listo pero sin probar (no hay Docker en la máquina de prueba) | `validacion/sandbox.py` |
| ESLint, npm audit, build, prueba de humo | Hecho | `validacion/motor.py` |
| Semgrep, Trivy | Se ejecutan si están instalados; si no, «omitida» | `validacion/motor.py` |
| Playwright | Pendiente (hoy: prueba de humo HTTP) | — |
| Tester + corrección automática | Hecho: interpreta y, si falla tras los cambios del modelo, revierte y reconstruye | `agentes/tester.py`, `orquestador.py` |
| Vista previa + informe + .zip | Hecho | `/preview/{id}/`, `/report`, `/entrega.zip` |
| AI Provider Manager | Hecho para Claude; OpenAI y Gemini declarados, sin conector | `ia/` |
| Prueba con modelo real | **Pendiente: falta la clave** | — |
| Servidor MCP para Deska | Hecho (8 herramientas, probado llamándolas) | `backend/mcp_server.py` |
| ¿Deska acepta MCP externo? | **Pendiente de confirmar** | `deska-panel/README.md` |
| Deployment Manager / Vercel | Estructura; conector pendiente (responde 501) | `despliegue/` |
| Supabase | Esquema escrito; la app aún guarda en JSON | `supabase/schema.sql`, `store.py` |
| Colas y workers | Tareas en segundo plano de FastAPI (suficiente para la demo) | `main.py` |

## Lo que más mejora la demo ahora

1. Probar con la clave real de Claude: el Adaptador traduce y recolorea toda la tienda.
2. Instalar Semgrep (`pip install semgrep`, en Linux/macOS) y Trivy en el servidor de la demo.
3. Una prueba de Playwright: abrir la tienda, buscar un producto y agregarlo al carrito.
4. Probar y documentar 2 bases más que construyan bien.
