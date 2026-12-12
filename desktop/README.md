# OpenMeld Desktop (Electron)

Ventana propia + backend en **tu PC**. Un solo puerto dinámico (API y web juntos).

## Flujo

1. Primera vez: instala deps (venv, pip, build del front, Playwright).
2. Elige un puerto libre en `127.0.0.1`.
3. Espera `/api/health` y abre `/inicio` en la ventana.
4. Al cerrar, mata el backend. Datos en `~/.openmeld/`.

## Arranque (desarrollo)

```bash
# Desde la raíz del repo
cd desktop
npm install
npm start
```

Requisitos en el PATH: `python3`/`python`, `npm`/`node`.  
Cursor CLI (`agent`) opcional para conectar tu cuenta.

## Por qué un solo puerto dinámico

Si el front llamara a un puerto fijo distinto al del API, verías errores de red.
Aquí FastAPI sirve también el `frontend/dist`, y Electron solo carga `http://127.0.0.1:<puerto-libre>/inicio`.

## Acceso directo (Linux)

Tras `npm start` una vez, puedes crear un `.desktop` que ejecute:

```bash
cd /ruta/al/repo/desktop && npm start
```
