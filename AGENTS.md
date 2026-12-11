# AGENTS.md — Mapa del Proyecto OpenMeld

> Índice principal para agentes de IA y colaboradores (< 200 líneas). El detalle vive en `docs/` y en el código.

## 1. Qué es OpenMeld
Describe la herramienta o el negocio digital que quieres crear. Nuestros agentes de IA buscan proyectos de código abierto, los combinan y los convierten en una aplicación funcional y personalizada, que puedes usar o comercializar según sus licencias, sin necesidad de saber programar.

## 2. Documentación clave
- **Inicio rápido y API:** [README.md](README.md)
- **Propuesta original:** [docs/propuesta.md](docs/propuesta.md)
- **Estado real frente al plan:** [docs/ESTADO.md](docs/ESTADO.md)
- **Decisiones de arquitectura (ADRs):** `docs/adr/`
  - [ADR-0001: Arquitectura y alcance MVP](docs/adr/0001-arquitectura-y-alcance-mvp.md)
- **Diseño UI (`shadcn/ui`):** [docs/ui/README.md](docs/ui/README.md)
- **Guías de trabajo:** [docs/guias/IA_docs_ADRs_AGENTS.md](docs/guias/IA_docs_ADRs_AGENTS.md)
- **Plan y requerimientos:** [docs/historial/PLAN_OPENMELD.md](docs/historial/PLAN_OPENMELD.md), [docs/historial/REQUERIMIENTOS_OPENMELD.md](docs/historial/REQUERIMIENTOS_OPENMELD.md)
- **Integración Deska (MCP):** [deska-panel/README.md](deska-panel/README.md)

## 3. Mapa del código
- `backend/app/orquestador.py` — Flujo de 3 fases y puntos de decisión del usuario.
- `backend/app/agentes/` — `entrevistador.py`, `investigador.py`, `evaluador.py`, `adaptador.py`, `tester.py`.
- `backend/app/ia/` — Gestor multi-proveedor (Claude, OpenAI, Gemini) con tope de tokens y modo de prueba sin clave.
- `backend/app/validacion/` — Sandbox (Docker o proceso local limpio), motor (`ESLint`, `npm audit`, `build`, `Semgrep`/`Trivy`, humo) y `Playwright`.
- `backend/app/herramientas/` — Búsqueda/descarga en GitHub y reglas de licencias.
- `backend/app/categorias/` — Configuración por vertical (actualmente `tiendas.json`).
- `backend/app/despliegue/` — Gestor de despliegue (Vercel; Render/Netlify pendientes).
- `backend/mcp_server.py` — Servidor MCP para Deska (8 herramientas).
- `frontend/` — Interfaz web en React + Vite + TypeScript + Tailwind CSS v4 + `shadcn/ui`.
- `supabase/schema.sql` — Esquema SQL diseñado (aún no conectado; persistencia actual en JSON en `store.py`).

## 4. Reglas y Skills para trabajar en este repo
Antes de editar una zona, lee la regla modular correspondiente en `.agents/rules/`:
- `01-metodologia.md` · `02-frontend.md` · `03-motor-y-api.md` · `04-validacion-y-seguridad.md` · `05-colaboracion.md`

Skills disponibles en `.agents/skills/` (basadas en `docs/guias/IA_docs_ADRs_AGENTS.md` y `docs/ui/`):
- `grill-me` · `ui-pro-max` · `impeccable-no-slop` · `orquestacion-loops`

Principios clave:
1. **La IA razona; las herramientas comprueban:** Las reglas de licencia, build y seguridad son deterministas; no las relajes en el evaluador.
2. **Validación local primero:** Probar cambios en local (`uvicorn app.main:app --reload --port 8000` y `npm run dev`) antes de hacer push a `main`.
3. **Documentar decisiones nuevas:** Cualquier cambio de stack, proveedor, categoría o arquitectura va en un nuevo ADR dentro de `docs/adr/`.
4. **Secretos fuera de git:** Nunca subir `.env`, claves de IA (`ANTHROPIC_API_KEY`, etc.), `GITHUB_TOKEN` ni `VERCEL_TOKEN`.
