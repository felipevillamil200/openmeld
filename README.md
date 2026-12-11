# openmeld
Una plataforma impulsada por agentes de IA que descubre, evalúa y ensambla repositorios de código abierto para crear productos de software funcionales, personalizados y comercializables según sus licencias, sin necesidad de programar ni reinventar lo que ya existe.

**Primer caso (Deskathon 2026): invitaciones interactivas** con confirmación de asistencia y
recordatorios. Describe tu evento y seis agentes la arman, revisan licencias, la publican y después
persiguen a los invitados que no han confirmado.

Requerimientos, alcance y reparto: [docs/REQUERIMIENTOS.md](docs/REQUERIMIENTOS.md).

## Cómo funciona

```
Descripción ──► Intérprete ──► Buscador ──► Revisor ──► Diseñador ──► Publicador ──► Verificador
  (formulario)    datos del      plantilla +   licencias    textos y      URL pública    la URL
                  evento         piezas de     (reglas      colores                      responde
                                 GitHub        fijas)
Panel del anfitrión ──► Perseguidor: un recordatorio por invitado pendiente (enlace de WhatsApp)
```

| Carpeta | Qué hay |
|---|---|
| `backend/` | API en Python (FastAPI) y los agentes, uno por archivo en `app/agents/` |
| `backend/app/catalog.json` | Catálogo curado: plantillas y piezas de código abierto |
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
| POST | `/api/projects` | Crea un proyecto y lanza los agentes (`{descripcion}`) |
| GET | `/api/projects/{id}/events` | Progreso en vivo (SSE) |
| GET | `/api/projects/{id}/panel` | Panel del anfitrión: invitados y totales |
| POST | `/api/projects/{id}/guests` | Agrega invitados (`{invitados: [{nombre, telefono}]}`) |
| PATCH | `/api/projects/{id}/invitation` | Completa fecha, hora o lugar |
| POST | `/api/projects/{id}/reminders` | El Perseguidor prepara recordatorios |
| GET | `/api/invitations/{slug}` | Datos públicos de la invitación (sin la lista de invitados) |
| POST | `/api/invitations/{slug}/rsvp` | Un invitado confirma |

El `id` del proyecto es la llave del panel: es largo y aleatorio, no se comparte con los invitados.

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
