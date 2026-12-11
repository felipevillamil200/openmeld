# ADR-0001: Arquitectura y alcance del MVP (OpenMeld — Deskathon 2026)

- **Estado:** Aceptado (implementado en el esqueleto actual)
- **Fecha:** 2026-12-11

## Contexto
OpenMeld busca convertir la descripción de un negocio o herramienta en una aplicación funcional combinando proyectos open source de GitHub. Para el Deskathon 2026 se requiere un prototipo end-to-end confiable, auditable y demostrable en vivo.

## Decisiones tomadas
1. **Vertical inicial del MVP:** Tiendas en línea para pequeños negocios (`backend/app/categorias/tiendas.json`), manteniendo el orquestador preparado para nuevas categorías.
2. **Arquitectura Backend + Frontend:**
   - **Backend:** Python 3.11+ con FastAPI (`backend/app/main.py`) + SSE para progreso en vivo (`/events`) + servidor MCP (`backend/mcp_server.py`) para integración con Deska.
   - **Frontend:** React + Vite + TypeScript (`frontend/`).
   - **Orquestación local:** `docker-compose.yml` para levantar API y web juntos.
3. **Principio "La IA razona; las herramientas comprueban":**
   - Reglas deterministas deciden licencias permitidas, construcción, tamaño y exclusiones (`422` en `/approve` si se intenta aprobar una base excluida).
   - Validación automática en entorno aislado (`npm install --ignore-scripts`, `ESLint`, `build`, `npm audit`, `Semgrep`/`Trivy` si están disponibles, prueba de humo y recorrido con `Playwright`).
   - Si una adaptación generada por IA rompe el build, el `Tester` revierte y reconstruye con reemplazos seguros por reglas.
4. **Resiliencia para demo (Modo sin clave / JSON store):**
   - El sistema opera en modo de prueba sin claves de IA usando respaldos deterministas.
   - Persistencia actual en JSON (`backend/app/store.py`) mientras se decide la conexión a Supabase (`supabase/schema.sql`).

## Consecuencias
- El equipo puede probar el flujo completo de punta a punta en local incluso sin credenciales de Claude/OpenAI/Gemini o Vercel.
- Cualquier nueva vertical, conector de despliegue o cambio a Supabase debe registrarse en un nuevo ADR (`0002-...`).
