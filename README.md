<div align="center">
  <img src="frontend/public/openmeld.svg" alt="Logo de OpenMeld" width="80" height="80" />
  <h1>OpenMeld</h1>
  <p><strong>No reinventes. Ensambla.</strong></p>
  <p><em>El mundo ya escribió el código. OpenMeld lo convierte en tu aplicación.</em></p>
  <p>
    <a href="https://openmeld.amplify.app/">
      <img src="https://img.shields.io/badge/Probar-OpenMeld-18181b?style=for-the-badge" alt="Probar OpenMeld" />
    </a>
    <a href="https://github.com/felipevillamil200/openmeld/releases/latest">
      <img src="https://img.shields.io/badge/Releases-Linux_AppImage%20%7C%20.deb-2563eb?style=for-the-badge" alt="Releases de OpenMeld" />
    </a>
    <a href="https://youtu.be/61psDDFVpGA">
      <img src="https://img.shields.io/badge/YouTube-Ver_presentación-red?style=for-the-badge&logo=youtube" alt="Ver presentación" />
    </a>
    <a href="LICENSE">
      <img src="https://img.shields.io/badge/License-Apache_2.0-0f766e?style=for-the-badge" alt="Licencia Apache 2.0" />
    </a>
  </p>
</div>

> **OpenMeld** es una plataforma de agentes de IA en versión **alpha** cuyo propósito es el **Vibe Assembly**: orquestar lo que ya funciona y aprovechar software de código abierto ya construido antes de recurrir al *vibe coding* desde cero.

**En 3 pasos:**
1. **Te hace preguntas:** entiende tu idea, define tus requisitos y límites contigo.
2. **Seleccionas qué repos deseas:** los agentes buscan en GitHub, califican y verifican fuentes y licencias; **tú eliges** cuáles usar.
3. **A orquestar:** elige continuar con otro orquestador externo (**recomendado por ahora**: prompt Markdown para **Deska**, **Orca** o **T3**) o probar el flujo interno de integración y pruebas (en validación).

> **Responsabilidad y alcance:** nuestra intención es el **Vibe Assembly**, pero **la responsabilidad recae en ti** por cómo descargues, reproduzcas, evalúes y uses los repositorios seleccionados y la aplicación resultante (muchos proyectos públicos existen solo para estudio o referencia, no para instalarse en producción). OpenMeld está en **alpha**, enfocado en aplicaciones web compatibles; no promete ahorro de tokens, compatibilidad universal ni certificación de seguridad o producción. Ver [docs/ESTADO.md](docs/ESTADO.md) y [Licencia y responsabilidad](#licencia-y-responsabilidad).

---

## Cómo funciona: las 8 etapas

```text
01 Te entiende ──► 02 Busca lo que ya existe ──► 03 Califica ──► 04 Verificador
   (entrevista)       (GitHub + evidencia)          (0-100 +        (licencias,
                                                     licencias)      seguridad)
                                                                        │
08 Lo prueba   ◄── 07 Construye e integra    ◄── 06 Orquestación ◄── 05 Eliges
   (Playwright        (adaptación, trasplante,      (plan versionado    (base +
    E2E y cierre)      Docker aislado)               que tú apruebas)    complementos)
```

| # | Etapa | Qué ocurre | Quién decide |
|---|---|---|---|
| **01** | **Te entiende** | Entrevista tipo *Grill Me* sin límite fijo de rondas para aterrizar requisitos y límites. | Tú confirmas los requisitos |
| **02** | **Busca lo que ya existe** | El Investigador consulta GitHub, inspecciona código real por commit y reúne candidatos pertinentes. | Agente (evidencia fijada) |
| **03** | **Califica** | El Evaluador puntúa cobertura, arquitectura, compatibilidad, licencias y esfuerzo de adaptación. | Agente + reglas fijas |
| **04** | **Verificador** | Revisa fuentes y dependencias (Semgrep, Trivy, OpenSSF/OSV, GuardDog informativo) y guarda un informe reutilizable con validación opcional por IA ([ADR-0046](docs/adr/0046-auditoria-inteligente-evidencias.md)). | Controles objetivos |
| **05** | **Eliges** | Lista única con base y complementos recomendados primero. Bloqueos solo por malware/virus confirmado o enlaces externos indebidos; lo demás se conserva como advertencia/revisión ([ADR-0047](docs/adr/0047-politica-global-seleccion-fuentes.md)). | **Tú eliges las fuentes** |
| **06** | **Orquestación** | Plan versionado con historias, referencias verificadas, dependencias y contratos de reutilización/trasplante. | **Tú autorizas el plan** |
| **07** | **Construye e integra** | Adapta e integra componentes en entorno aislado (Docker / proceso local limpio) sin modificar los repositorios originales. | Agentes dentro del alcance |
| **08** | **Lo prueba como cliente** | Tester Playwright E2E con pruebas protegidas: ejecuta, detecta fallos, corrige y vuelve a probar. Si falta evidencia, bloquea la entrega. | Criterios verificables |

> **Estado actual en el modo visual web (importante):** la **etapa 06 (Orquestación) y el recorrido hasta la etapa 08** todavía no están terminados ni suficientemente validados en su totalidad (funcionalidades y entrega completa). De seguir por la ruta interna es probable encontrar errores.
>
> **Camino recomendado por ahora:** al llegar a **Orquestación**, elige la **segunda opción — «Usar otro orquestador»**, que genera un **prompt en Markdown** (copiable o descargable) con tus requisitos, repositorios seleccionados, commits, licencias y seguridad para continuar en orquestadores externos como **Deska**, **Orca** o **T3**. *(El piloto puntual `7d93a61f24bc508e` se verificó en un escenario controlado, pero aún no validamos todas las funcionalidades ni la entrega general hasta la etapa 08.)*

**Principio rector:** *La IA razona; las herramientas comprueban.* Ninguna vista ni recomendación permite saltarse controles de seguridad, licencias o aislamiento antes de instalar, construir o entregar.

<p align="center">
  <img src="frontend/public/shots/sistema-inicio-actual.jpg" alt="Pantalla de inicio de OpenMeld" width="32%" />
  <img src="frontend/public/shots/sistema-entrevista-actual.jpg" alt="Entrevista de requisitos en OpenMeld" width="32%" />
  <img src="frontend/public/shots/sistema-buscar-actual.jpg" alt="Diagnóstico de seguridad y selección de fuentes" width="32%" />
</p>

---

## Capacidades principales

- **Vibe Assembly + SPARI + Trasplante (experimental):** Perfiles activables por proyecto que orientan la búsqueda por capacidades, fijan un contrato revisable de integración, verifican procedencia de cambios y vinculan la entrega a pruebas reales ([ADR-0027](docs/adr/0027-perfil-reutilizacion-spari.md), [ADR-0028](docs/adr/0028-perfil-trasplante.md), [ADR-0034](docs/adr/0034-ensamblaje-v4-lotes-donantes.md)).
- **Constructor `mini-SWE-agent` (V1 y V2):** Núcleo MIT vendorizado sobre el transporte y sandbox propios de OpenMeld. V1 está sellado con el piloto público certificado; V2 añade un perfil continuo full-stack/multiservicio con aprovisionamiento nativo en Docker ([ADR-0036](docs/adr/0036-constructor-mini-swe-agent.md), [ADR-0038](docs/adr/0038-constructor-miniswe-workspace-v2.md), [ADR-0040](docs/adr/0040-aprovisionamiento-nativo-docker.md)).
- **Tester V4 con Playwright:** Referencias ARIA nativas, planes/casos recuperables y suites protegidas que verifican cada criterio en Chromium real ([ADR-0037](docs/adr/0037-tester-playwright-v4.md)).
- **Tres formas de conectar tu IA:**
  - **API Key:** OpenAI, Claude, Gemini, OpenRouter y proveedores compatibles (cifrada opcionalmente en Windows).
  - **CLI local:** Herramientas autorizadas en tu equipo (por ejemplo Codex, Antigravity u otras CLIs detectadas).
  - **LLM local:** Modelos servidos con Ollama o LM Studio en tu propia máquina.
  - Incluye **presupuesto opcional en tokens estimados** por proyecto y registro de consumo por motor.
- **Identidad GitHub obligatoria (Device Flow):** Vincula cada proyecto a tu cuenta tanto en la web como en el CLI. En Windows local la sesión se guarda cifrada en SQLite + DPAPI ([ADR-0048](docs/adr/0048-deteccion-ia-sesion-github.md), [ADR-0049](docs/adr/0049-sesion-github-persistente.md), [ADR-0050](docs/adr/0050-entrega-github-modo-local-estable.md)).
- **Dos formas de trabajar sobre el mismo proyecto:** Interfaz web y **CLI local** (`openmeld`) para consultar e inspeccionar proyectos desde Antigravity, Codex, VS Code, Cursor u otro IDE con terminal.
- **Integración con Deska (MCP):** Servidor MCP en `backend/mcp_server.py` (8 herramientas) y dos paneles comunitarios: *OpenMeld Estado* y *OpenMeld Licencias* ([deska-panel/README.md](deska-panel/README.md)).

### Evidencia real (piloto alpha)

Un piloto público con IA real (`7d93a61f24bc508e`) integró dos repositorios MIT (`ahmed62001/react-todo-app` + `JomsCode21/JSON-to-CSV-lite`) para añadir exportación CSV a un gestor de tareas:

- **6/6** escenarios E2E funcionales y **2/2** exploraciones complementarias aprobadas en Chromium.
- **ZIP final** auditado y reconstruido de forma independiente (**2/2** criterios verificados con parser CSV y procedencia comprobada).
- Informe completo: [qa/reports/v4-real-pilot-7d93a61f24bc508e.md](qa/reports/v4-real-pilot-7d93a61f24bc508e.md) · [qa/reports/v4-independent-7d93a61f24bc508e.json](qa/reports/v4-independent-7d93a61f24bc508e.json).

*Nota:* Este caso demuestra la viabilidad del enfoque en un escenario concreto; no certifica compatibilidad general con otros proyectos, proveedores o entornos de producción.

---

## Empezar en tu PC

Requisitos: **Python 3.11+**, **Node.js 20+** (Docker opcional/recomendado para aislamiento y aprovisionamiento nativo de contenedores).

### 1. Configurar el inicio de sesión con GitHub (obligatorio)

La pantalla de inicio y el CLI requieren iniciar sesión con GitHub mediante **Device Flow**:

1. Ve a **https://github.com/settings/developers** → **OAuth Apps** → **New OAuth App**.
2. Completa la URL local (`http://localhost:5173`), crea la app y **activa `Enable Device Flow`**.
3. Copia el **Client ID** *(no necesitas Client Secret)* y añádelo a `backend/.env` como `GITHUB_CLIENT_ID=...`.

### 2. Instalar y ejecutar (backend + frontend)

```bash
# Clonar
git clone https://github.com/felipevillamil200/openmeld.git
cd openmeld

# Backend (terminal 1)
cd backend
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Linux/macOS:          source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium   # para pruebas de navegador
cp .env.example .env                    # agrega GITHUB_CLIENT_ID (y opcionalmente GITHUB_TOKEN o claves de IA)
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Frontend (terminal 2)
cd ../frontend
npm ci
npm run dev                             # http://localhost:5173
```

En Windows, al arrancar Uvicorn sobre `127.0.0.1`, [backend/app/modo_arranque.py](backend/app/modo_arranque.py) activa automáticamente el modo local y guarda datos/sesiones fuera del repo (`~/.openmeld/`).

### Lanzadores rápidos, escritorio y Docker

| Opción | Comando / Ubicación | Detalle |
|---|---|---|
| **Windows (API + web dev)** | `DESARROLLO.cmd` o `.\scripts\desarrollo.ps1` | Arranca backend (`:8000`) y frontend (`:5173`) |
| **Un solo puerto local** | `./scripts/abrir-en-tu-pc.sh` · `.\scripts\abrir-en-tu-pc.ps1` | API + web servidos juntos en `http://127.0.0.1:8765` |
| **App de escritorio** | `cd desktop && npm install && npm start` | Electron + backend local ([desktop/README.md](desktop/README.md)) |
| **Instaladores Linux** | [GitHub Releases](https://github.com/felipevillamil200/openmeld/releases/latest) | `.AppImage` y `.deb` vía GitHub Actions (`.exe` Windows en preparación) |
| **Docker Compose** | `docker compose up --build` | Web en `:5173`, API en `:8000` |

### Variables útiles en `backend/.env`

| Variable | Uso |
|---|---|
| `GITHUB_CLIENT_ID` | **Requerida** para iniciar sesión con GitHub (Device Flow). |
| `GITHUB_TOKEN` | Opcional; amplía la cuota de consultas a GitHub (5 000/h en vez de 60/h). |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / `GEMINI_API_KEY` | Opcionales; también puedes conectar API Keys, CLIs o LLMs locales desde la UI. |
| `OPENFORGE_MOCK=1` | Fuerza el modo de prueba por reglas sin llamar a modelos de IA. |
| `OPENFORGE_SANDBOX` | `auto` (Docker si existe), `docker` o `local`. |
| `VERCEL_TOKEN` | Opcional; habilita el botón de despliegue en Vercel. |
| `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` | Opcional; copia de respaldo de proyectos y eventos en Supabase. |

**Nunca subas `backend/.env` ni credenciales al repositorio.**

---

## CLI local y servidor MCP

### CLI local (para tu IDE o agente de IA)

```powershell
openmeld login
openmeld doctor --json
openmeld projects --json
openmeld resume <project_id> --json
openmeld watch <project_id>
```

La primera entrega del CLI es de consulta segura sobre el mismo almacenamiento local que usa la web. Guía completa: [docs/CLI_LOCAL.md](docs/CLI_LOCAL.md).

### Servidor MCP (Deska / clientes MCP)

```bash
cd backend
python mcp_server.py                   # stdio
python mcp_server.py streamable-http   # http://localhost:8001/mcp
```

---

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `backend/app/orquestador.py`, `orquestacion*.py` | Flujo de las 8 etapas, checkpoints, recuperación y planes versionados |
| `backend/app/agentes/` | Entrevistador, Investigador, Evaluador, Calificación, Recomendación, Planificador, SPARI, Ensamblaje V4, `mini-SWE-agent` (V1/V2) y Tester V4 |
| `backend/app/ia/` | Proveedores (API Key, CLI, LLM local), bóveda, catálogo, sesiones y telemetría |
| `backend/app/validacion/` | Sandbox, motor de validación, preflight, cadena de suministro, Playwright y preview reiniciable |
| `backend/app/herramientas/` | GitHub, mapa sintáctico y verificación de licencias |
| `backend/app/runtime_*.py` | Runtime local y Docker multiservicio, políticas de capacidad, dependencias y admisión |
| `backend/app/auth_github.py`, `github_sesiones.py` | GitHub OAuth Device Flow y almacenamiento cifrado (SQLite + DPAPI en Windows) |
| `backend/mcp_server.py` | Servidor MCP (8 herramientas) |
| `frontend/` | Web en React + Vite + TypeScript + Tailwind CSS v4 + `shadcn/ui` |
| `desktop/` | Aplicación de escritorio (Electron) y empaquetado `.AppImage` / `.deb` / `.exe` |
| `deska-panel/` | Paneles *OpenMeld Estado* y *OpenMeld Licencias* para Deska |
| `openmeld_cli.py`, `openmeld.cmd`, `openmeld.ps1` | CLI local multiplataforma |
| `qa/` | Suites de regresión y reportes de verificación/pilotos |
| `docs/` | Estado, ADRs (`docs/adr/`), API, CLI, despliegue y guías |
| `AGENTS.md`, `.agents/` | Mapa, reglas modulares y referencias de orquestación para agentes |

---

## Seguridad

- El código de terceros se analiza antes de instalarse o ejecutarse (`preflight`, licencias, Semgrep, Trivy, OpenSSF/OSV y GuardDog informativo en el Verificador).
- Las construcciones corren aisladas (Docker con límites y sin secretos del servidor, o proceso local limpio con `--ignore-scripts`).
- Los archivos generados/ensamblados y el `.zip` validan rutas para evitar *path traversal* y preservan atribuciones y huellas.
- Las credenciales viven fuera del repositorio (variables de entorno o bóveda cifrada por identidad en modo local) y nunca se envían a los modelos.
- Los proyectos son privados por identidad de GitHub tanto en la web como en el CLI.

---

## Documentación

- **Estado real y pendientes:** [docs/ESTADO.md](docs/ESTADO.md)
- **Mapa para agentes y colaboradores:** [AGENTS.md](AGENTS.md)
- **Decisiones de arquitectura (ADRs):** [docs/adr/](docs/adr/)
- **API REST y SSE (y `/docs` en vivo):** [docs/API.md](docs/API.md)
- **CLI local:** [docs/CLI_LOCAL.md](docs/CLI_LOCAL.md)
- **Despliegue (Render / Vercel / Docker / Supabase):** [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md)
- **Escritorio:** [desktop/README.md](desktop/README.md) · **Deska:** [deska-panel/README.md](deska-panel/README.md) · **QA:** [qa/README.md](qa/README.md)

---

## Equipo

Nacido en el **Deskathon 2026** y evolucionado por:

- [@felipevillamil200](https://github.com/felipevillamil200)
- [@eeytm](https://github.com/eeytm)
- [@emanuup](https://github.com/emanuup)
- [@emersonrodriguez1455-lang](https://github.com/emersonrodriguez1455-lang) (Emerson Sontay)

## Historial de estrellas

<a href="https://www.star-history.com/#felipevillamil200/openmeld&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=felipevillamil200/openmeld&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=felipevillamil200/openmeld&type=Date" />
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=felipevillamil200/openmeld&type=Date" />
  </picture>
</a>

---

## Créditos e inspiraciones

OpenMeld también se construyó apoyándose en metodologías y proyectos open source públicos (sin instalarlos como skills externas ni copiarlos como dependencias cuando se indica «inspiración»):

- **Grill Me** — [mattpocock/skills](https://github.com/mattpocock/skills) (Matt Pocock): inspiración para la entrevista de requisitos y la organización de `docs/` ([IA_docs_ADRs_AGENTS.md](docs/guias/IA_docs_ADRs_AGENTS.md)).
- **SPARI** — [tonnestate/SPARI](https://github.com/tonnestate/SPARI) (`Apache-2.0`, v0.1.7): inspiración para el perfil de reutilización inteligente ([ADR-0027](docs/adr/0027-perfil-reutilizacion-spari.md)).
- **Repo Transplant** — [hs-hui/repo-transplant](https://github.com/hs-hui/repo-transplant) (`MIT`, v1.0.4): inspiración para el perfil nativo de trasplante de funcionalidades ([ADR-0028](docs/adr/0028-perfil-trasplante.md)).
- **mini-SWE-agent** — [SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) (`MIT`, v2.4.6): núcleo vendorizado del constructor ([ADR-0036](docs/adr/0036-constructor-mini-swe-agent.md)).
- **Orquestación, loops y pruebas (referencias en `.agents/references/`):** [orchestration-workflow](https://github.com/NuttapongPun/orchestration-workflow) (`MIT`), [subagent-orchestrator-skill](https://github.com/Glaicer/subagent-orchestrator-skill) (`MIT`), [opencode-ralph](https://github.com/ZaddyAman/opencode-ralph) (`MIT`), [Playwright Test Agents](https://github.com/microsoft/playwright) y [Playwright MCP](https://github.com/microsoft/playwright-mcp) (`Apache-2.0`).
- **Contexto, seguridad y UI:** [Repomix](https://github.com/yamadashy/repomix), [Aider RepoMap](https://aider.chat/docs/repomap.html), [GuardDog](https://github.com/DataDog/guarddog), [OpenSSF Malicious Packages](https://github.com/ossf/malicious-packages), [shadcn/ui](https://github.com/shadcn-ui/ui), [py-tree-sitter](https://github.com/tree-sitter/py-tree-sitter) y las prácticas visuales *Impeccable / Better UI / No AI Slop* ([IA_docs_ADRs_AGENTS.md](docs/guias/IA_docs_ADRs_AGENTS.md)).
- **Repositorios públicos usados en pilotos y evaluaciones (no incluidos en OpenMeld):** [ahmed62001/react-todo-app](https://github.com/ahmed62001/react-todo-app), [JomsCode21/JSON-to-CSV-lite](https://github.com/JomsCode21/JSON-to-CSV-lite), [taniarascia/mvc](https://github.com/taniarascia/mvc), [Ayushgautam16/Keep-your-records](https://github.com/Ayushgautam16/Keep-your-records), [Nirmalkoswatta/Todo-app](https://github.com/Nirmalkoswatta/Todo-app), [zaidmukaddam/vif](https://github.com/zaidmukaddam/vif) y [Rahulbabar222/Donezo-LocalStorage](https://github.com/Rahulbabar222/Donezo-LocalStorage).

El listado detallado con commits fijados y avisos de copyright está en [NOTICE](NOTICE).

---

## Licencia y responsabilidad

OpenMeld se distribuye bajo la licencia **Apache License 2.0**. Consulta el texto oficial completo (sin modificar) en [LICENSE](LICENSE) y los avisos de copyright y componentes de terceros en [NOTICE](NOTICE).

> **Importante:** La licencia **Apache-2.0 cubre únicamente el código de OpenMeld**, **no** las aplicaciones generadas o ensambladas por la herramienta. Cada aplicación resultante permanece sujeta a las licencias de los repositorios y dependencias de código abierto que la componen.

### Responsabilidad y uso de repositorios de terceros

OpenMeld es una herramienta de **Vibe Assembly**: su propósito es orquestar lo que ya funciona y aprovechar software ya construido antes de recurrir al *vibe coding* desde cero. No reemplaza el criterio técnico, legal ni de seguridad de quien la utiliza.

- **La responsabilidad recae en el usuario:** quien descarga OpenMeld, inicia sesión con su cuenta de GitHub, selecciona repositorios y ejecuta o distribuye el resultado asume el riesgo y la responsabilidad de su uso (en línea con las secciones 7 y 8 de [LICENSE](LICENSE)).
- **No todo repositorio público está listo para instalarse:** en GitHub existen miles de proyectos open source publicados únicamente para estudio, referencia o para entender su arquitectura, sin mantenimiento, garantías de seguridad ni compatibilidad para producción.
- **Evaluación posterior al ensamblaje:** aunque OpenMeld ejecuta controles objetivos y pruebas antes de habilitar la entrega, es deber del usuario evaluar si cada repositorio seleccionado y la aplicación ensamblada le convienen técnica, legal y operacionalmente antes de usarlos o publicarlos.

El código de terceros incluido o referenciado (como `mini-SWE-agent` bajo MIT y las referencias de *Playwright Test Agents* bajo Apache-2.0) conserva sus propias licencias y avisos originales, detallados en [NOTICE](NOTICE).
