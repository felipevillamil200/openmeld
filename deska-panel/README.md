# Panel de Deska (+10 puntos)

Pendiente (dueño: EEY TM). Lo que sabemos de las reglas de los paneles comunitarios de Deska:

- Una carpeta con `panel.json` (schema 1, `id`, `name`, `version`, `description` de máx. 140
  caracteres, `author`, `sdk`, `contributes.panel.entry`). Se sirve en un sandbox.
- El SDK es `window.deska` (`deska.ready`, `storage`, `files`, `agent`).
- Red: solo hosts `https` declarados en `network`, que deben responder con CORS `*`.
  Sin secretos, sin `localStorage` y sin CDN.
- Acciones para otros agentes (+3): `"permissions": ["agent"]`, sdk 4, máximo 16 acciones.
  **Un panel con acciones de agente no puede declarar red**, así que el +3 va en un segundo panel
  sin red.
- Deska revisa cada versión antes de publicarla: mandarlo a revisión el viernes a las 15:00.
- El `id` no puede empezar con `dev-` ni `deska-`.

Plan:
1. **Panel con red (+7):** muestra el estado de un proyecto de OpenForge (agentes, informe de validación) llamando a nuestra API
   desplegada. La API debe responder con `Access-Control-Allow-Origin: *` en esas rutas.
2. **Panel sin red (+3):** acciones locales útiles para otros agentes, por ejemplo
   `revisar_licencia(spdx, modo)` con las mismas reglas de `backend/app/herramientas/licencias.py`.
3. Además existe `backend/mcp_server.py` (servidor MCP con las 8 herramientas). Falta confirmar si Deska acepta servidores MCP externos.

Verificar los nombres exactos de los campos en la documentación de Deska antes de enviarlo.
