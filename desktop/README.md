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

## Instaladores (.exe / AppImage / DMG)

```bash
cd desktop
npm install
npm run dist:win     # OpenMeld-Setup-0.1.0.exe  (mejor en Windows o CI)
npm run dist:linux   # AppImage + .deb
npm run dist:mac     # .dmg (en macOS)
```

Salida: `desktop/dist-installers/`.  
CI: `.github/workflows/desktop-release.yml` adjunta assets al publicar un Release en GitHub.  
La landing enlaza a `https://github.com/felipevillamil200/openmeld/releases/latest`.

Requisitos en el PATH: `python3`/`python`, `npm`/`node`.  
Cursor CLI (`agent`) opcional para conectar tu cuenta.  
El instalador empaqueta backend + `frontend/dist`; al primer arranque crea el venv e instala pip.

## Por qué un solo puerto dinámico

Si el front llamara a un puerto fijo distinto al del API, verías errores de red.
Aquí FastAPI sirve también el `frontend/dist`, y Electron solo carga `http://127.0.0.1:<puerto-libre>/inicio`.

## Acceso directo (Linux)

Tras `npm start` una vez, puedes crear un `.desktop` que ejecute:

```bash
cd /ruta/al/repo/desktop && npm start
```
