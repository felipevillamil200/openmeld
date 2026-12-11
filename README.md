# openmeld
Una plataforma impulsada por agentes de IA que descubre, evalúa y ensambla repositorios de código abierto para crear productos de software funcionales, personalizados y comercializables según sus licencias, sin necesidad de programar ni reinventar lo que ya existe.

**Primer caso (Deskathon 2026): invitaciones interactivas** con confirmación de asistencia y
recordatorios. Describe tu evento y seis agentes la arman, revisan licencias, la publican y después
persiguen a los invitados que no han confirmado.

Requerimientos, alcance y reparto: [docs/REQUERIMIENTOS.md](docs/REQUERIMIENTOS.md).

## Cómo funciona

```
Descripción + uso (personal/comercial)
  │
  ├─ Fase 1 ─► Intérprete ─► Buscador ─────────► Revisor ───────────► TÚ APRUEBAS
  │            elige el kit   piezas del catálogo  licencias según el    qué piezas usar
  │            y entiende     + datos vivos de     uso (reglas fijas)    (las excluidas
  │                           GitHub                                     no se pueden)
  └─ Fase 2 ─► Diseñador ─► Ensamblador ──────────► Publicador ─► Verificador
               textos        proyecto con SOLO las    URL pública   la URL responde, solo
                             piezas aprobadas + sus                 lo aprobado en el código,
                             licencias completas (.zip)             licencias, y que compila
Panel del anfitrión ──► Perseguidor: un recordatorio por invitado pendiente (enlace de WhatsApp)
```

**Motor y kits.** El motor (`backend/app/motor/`) no sabe de invitaciones: orquesta agentes, revisa
licencias, ensambla, verifica y controla el gasto. Cada tipo de producto es un **kit**
(`backend/app/kits/<id>/`) con su catálogo de piezas, sus agentes propios y la plantilla del proyecto.
Hoy existe el kit **Invitaciones**; si alguien pide algo que ningún kit arma, los agentes lo dicen.

**Reutilización real.** Cada pieza del catálogo trae un **conector** (el archivo que la integra) y su
paquete npm. El Ensamblador copia solo los conectores aprobados, los importa en `src/piezas.js`, fija
sus versiones en `package.json` y copia el texto completo de cada licencia desde GitHub a
`THIRD_PARTY_LICENSES.md`. La versión publicada también carga solo lo aprobado.

| Carpeta | Qué hay |
|---|---|
| `backend/app/motor/` | Motor universal: orquestador, Revisor, Ensamblador, Verificador, GitHub, modelo y presupuesto |
| `backend/app/kits/invitaciones/` | Kit de invitaciones: catálogo, agentes propios y `plantilla/` del proyecto entregable |
| `backend/app/kits/invitaciones/plantilla/src/conectores/` | Un conector por pieza de código abierto |
| `frontend/` | Web en React + Vite: inicio, progreso en vivo, invitación y panel |
| `frontend/public/models/` | Modelos 3D (`.glb`) de cada plantilla |
| `deska-panel/` | Panel para Deska (pendiente) |
| `docs/` | Requerimientos |

## Correr en local

Requisitos: Python 3.11+ y Node 20+.

**1. API** (en una terminal):

```powershell
cd backend
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Sin `ANTHROPIC_API_KEY` en `.env`, los agentes corren en **modo de prueba** (respuestas fijas, sin
gastar). Con la clave, usan el modelo de `OPENMELD_MODEL`. Revisa `http://127.0.0.1:8000/api/health`.

**2. Web** (en otra terminal):

```powershell
cd frontend
npm install
npm run dev
```

Abre `http://localhost:5173`, elige un ejemplo y toca **Ármalo**.

## API

| Método | Ruta | Para qué |
|---|---|---|
| POST | `/api/projects` | Crea un proyecto y lanza la fase 1 (`{descripcion, modo}`) |
| POST | `/api/projects/{id}/approve` | El usuario aprueba piezas y lanza la fase 2 (`{repos: [...]}`) |
| GET | `/api/projects/{id}/entrega.zip` | Descarga el proyecto armado |
| GET | `/api/projects/{id}/events` | Progreso en vivo (SSE) |
| GET | `/api/projects/{id}/panel` | Panel del anfitrión: invitados y totales |
| POST | `/api/projects/{id}/guests` | Agrega invitados (`{invitados: [{nombre, telefono}]}`) |
| PATCH | `/api/projects/{id}/invitation` | Completa fecha, hora o lugar |
| POST | `/api/projects/{id}/reminders` | El Perseguidor prepara recordatorios |
| GET | `/api/invitations/{slug}` | Datos públicos de la invitación (sin la lista de invitados) |
| POST | `/api/invitations/{slug}/rsvp` | Un invitado confirma |

El `id` del proyecto es la llave del panel: es largo y aleatorio, no se comparte con los invitados.

## Límites

- **Tokens:** cada proyecto tiene un tope (`OPENMELD_TOKENS_POR_PROYECTO`, 60 000 por defecto) y cada
  llamada otro (`OPENMELD_TOKENS_POR_LLAMADA`). Al llegar al tope, los agentes usan su respaldo y el
  producto se entrega igual. El gasto se ve en la pantalla de entrega y en `openmeld.json`.
- **Proyectos:** máximo `OPENMELD_PROYECTOS_POR_HORA` por visitante.
- **Licencias:** reglas fijas en `motor/revisor.py`; el modelo no decide qué se puede usar.

## Agregar un kit nuevo

1. Copia `backend/app/kits/invitaciones/` con otro nombre.
2. Escribe su `catalogo.json` (cada pieza con `repo`, `licencia_conocida`, `npm` y `conector`) y un
   conector por pieza en `plantilla/src/conectores/`.
3. Implementa los métodos de `Kit` (ver `motor/kit.py`) y regístralo en `motor/registro.py`.

## Desplegar

- **API en Railway:** raíz `backend/`, comando
  `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Variables: las de `.env.example`, con
  `PUBLIC_URL` = URL de la web, `API_URL` = URL pública de la API y `CORS_ORIGINS` = URL de la web.
  Los datos viven en `backend/data/db.json`: en Railway, monta un volumen ahí o pásalo a Supabase
  (todo el acceso a datos está en `app/store.py`).
- **Web en Vercel:** raíz `frontend/`, variable `VITE_API_URL` = URL de la API. Agrega una regla
  para que todas las rutas sirvan `index.html` (rutas de React).

## Piezas de código abierto que usa

| Pieza | Licencia | Para qué |
|---|---|---|
| [google/model-viewer](https://github.com/google/model-viewer) | Apache-2.0 | Modelo 3D animado |
| [catdad/canvas-confetti](https://github.com/catdad/canvas-confetti) | ISC | Confeti al confirmar |
| [soldair/node-qrcode](https://github.com/soldair/node-qrcode) | MIT | Pase QR |

El catálogo también tiene [immich-app/immich](https://github.com/immich-app/immich) (AGPL-3.0) para
álbumes de fotos: el Revisor lo excluye porque su licencia obligaría a liberar el código al publicar
en internet. Así se ve en la demo que el Revisor sí decide.
