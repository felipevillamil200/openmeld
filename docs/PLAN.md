# Plan de ejecución — OpenMeld · Deskathon 2026

> Ahora: viernes 11 dic, 11:10 (UTC−6). Entrega: sábado 12 dic, 12:00 (UTC−6). Quedan ~25 h con una noche en medio.
> Todas las horas van en UTC−6 (México/Guatemala). **Colombia: súmale 1 hora.**
> Regla del plan: si vamos atrasados, recortamos alcance; nadie se desvela para salvar algo.

## 0. Actualización (vie 11 dic, tarde) · rama `motor-universal`

Hecho a pedido de Felvill, encima del esqueleto:
- **Motor universal separado del caso:** `backend/app/motor/` (genérico) y `backend/app/kits/invitaciones/`
  (el caso). Las rutas `backend/app/agents/...` de abajo ahora están en esas dos carpetas.
- **El usuario aprueba los repos:** los agentes se detienen tras el Revisor; el usuario marca qué piezas usar.
- **Reutilización real:** el Ensamblador arma un proyecto (.zip) con solo los conectores aprobados, sus
  paquetes npm y el texto completo de cada licencia; la versión publicada también carga solo lo aprobado.
- **Modo personal/comercial:** hecho (selector en el inicio + reglas en `motor/revisor.py`). Emma ya no
  necesita hacer ese PR; queda para ella la revisión de seguridad.
- **Límites:** tope de tokens por proyecto y por llamada, y de proyectos por visitante.
- **Verificador:** 6 comprobaciones, incluida instalar y compilar el .zip. Probado con un paquete saboteado:
  detecta las cuatro trampas.
- **Falta:** probar con el modelo real (no hay clave todavía).

## 1. Decisiones que hay que cerrar YA

| # | Decisión | Recomendación | Cierra | Hora límite |
|---|---|---|---|---|
| D1 | Caso de la demo | **Invitaciones interactivas.** Ya está armado y probado en modo de prueba; cambiarlo cuesta el día entero. | Todos | Vie 11:45 |
| D2 | Fusionar PR #1 | **Sí, hoy.** Todos parten de `main`. | Felvill | Vie 12:00 |
| D3 | Proveedor del modelo | **Claude**, porque `llm.py` ya lo usa. Modelo `claude-sonnet-5-5` vía `OPENMELD_MODEL`. Gemini queda de respaldo (solo cambia `backend/app/agents/llm.py`). | Felvill pone la clave | Vie 12:00 |
| D4 | Tailwind / shadcn | **Después del hackathon.** `styles.css` ya funciona y migrar no suma puntos. | EEY TM + Emma | Vie 11:45 |
| D5 | Dónde desplegar | **Railway** (API) + **Vercel** (web), como dice el README. Render gratis se duerme y puede cortar el progreso en vivo. | EmerPG | Vie 12:00 |
| D6 | Datos | **JSON + volumen de Railway** en `backend/data/`. Supabase no entra. | EmerPG | Vie 12:00 |

**Costo estimado (D3):** cada evento hace unas 3 llamadas (Intérprete, Diseñador, Perseguidor), aproximadamente 6 mil tokens de entrada y 3 mil de salida.

| Modelo | Por evento | 200 corridas |
|---|---|---|
| Opus 5.5 | ~0.08 USD | ~17 USD |
| Sonnet 5.5 | ~0.04 USD | ~8 USD |
| Haiku 5.5 | <0.01 USD | <1 USD |

Felvill pone un tope de gasto de 20 USD en la consola del proveedor.

## 2. Reparto por persona

Cada archivo tiene un solo dueño. Si necesitas un cambio en un archivo ajeno, pídeselo al dueño por Discord.

| Persona | Archivos que le pertenecen | Tareas |
|---|---|---|
| **Felvill** | `backend/app/agents/llm.py`, `interprete.py`, `disenador.py`, `perseguidor.py`, `buscador.py`, `pipeline.py`, `backend/app/catalog.json`, `README.md` | 1. Fusionar PR #1. 2. Primera corrida con modelo real (`messages.parse` nunca se ha probado con clave). 3. Afinar prompts con 5 descripciones distintas. 4. Comprobar que si el modelo falla, cada agente usa su respaldo. 5. `GITHUB_TOKEN` para no topar el límite de 60 consultas por hora. 6. README final. |
| **Emma [MIAU]** | `backend/app/agents/revisor.py`, `backend/app/security.py` (nuevo), `deska-panel/acciones/` (nuevo), sección de seguridad en `docs/REQUERIMIENTOS.md` | 1. Modo personal/comercial (ver abajo). 2. Panel Deska **sin red** (+3) con `revisar_licencia(spdx)` y `armar_recordatorio(nombre, enlace)`. 3. Revisión de seguridad (ver abajo). |
| **EmerPG** | `backend/app/main.py`, `backend/app/store.py`, `backend/app/models.py`, `backend/requirements.txt`, `backend/.env.example`, configuración de Railway y Vercel, `deska-panel/anfitrion/` (nuevo) | 1. Desplegar API y web antes de las 13:30, aunque sea en modo de prueba. 2. Montar el volumen. 3. Panel Deska **con red** (+7): totales y pendientes desde `GET /api/projects/{id}/panel`. 4. Prueba completa desde dos celulares. |
| **EEY TM** | `frontend/src/**`, `frontend/public/models/*.glb`, `frontend/index.html`, video | 1. Selector "Uso personal / Uso comercial" en `Inicio.tsx` y `api.ts`. 2. `estrellas.glb` primero; los otros tres solo si sobra tiempo. 3. Vista "bajo el capó" en `Proyecto.tsx`: repos, licencias, enlaces y la razón del Revisor. 4. Pulido de `Invitacion.tsx` y `Panel.tsx`. 5. Capturas y edición del video. |

**Modo personal/comercial.** Es la única excepción a la regla de dueños: Emma hace un solo PR chico antes de las 13:00 que toca cuatro lugares.
- `models.py`: `NewProject` gana `modo: Literal["personal","comercial"] = "comercial"`.
- `main.py`: guarda `modo` en el proyecto.
- `pipeline.py`: llama `revisor.revisar(m, modo)`.
- `revisor.py`: en `personal`, AGPL y GPL pasan a `con_aviso`; en `comercial` se quedan `excluida`, como hoy.

EEY TM manda `modo` desde el formulario. EmerPG y Felvill aprueban ese PR antes de tocar esos archivos.

**Seguridad (Emma).** Emma escribe todo en `security.py` y EmerPG lo conecta en `main.py` con una línea.
- CORS: la web en la lista de orígenes; la ruta del panel debe responder `*` porque Deska lo pide.
- Límite de peticiones en `POST /api/projects` y `/reminders`, porque cada una gasta modelo.
- El id del panel nunca debe aparecer en la página pública ni en los logs.
- Buscar secretos en el repo y en el historial de git.
- Los límites de entrada ya existen en `models.py`; falta limitar `InvitationPatch` y `guest_id`.

**Deska.** `deska-panel/README.md` dice que Deska revisa cada versión y sugiere mandarla el viernes a las 15:00. **Verificar** en la documentación oficial la hora límite y los nombres exactos de los campos de `panel.json`. El panel con red necesita la API ya desplegada, por eso el despliegue va primero.

## 3. Cronograma

| Hora (UTC−6) | Qué pasa |
|---|---|
| Vie 11:30–11:45 | **Llamada 0** (15 min): cerrar D1–D6 y confirmar el reparto. |
| 11:45–13:30 | Felvill: fusiona PR #1 y hace la corrida real en local. EmerPG: despliegue. Emma: PR de `modo`. EEY TM: selector y arranque de `estrellas.glb`. |
| **13:30** | **Punto de control 1** (10 min): la URL pública abre y `/api/health` responde. |
| 13:30–15:00 | Emma y EmerPG: los dos paneles Deska. Felvill: clave en Railway y prompts. EEY TM: modelo 3D. |
| **15:00** | Enviar los paneles a revisión de Deska (**verificar** requisito). |
| 15:00–16:00 | Comida. |
| 16:00–19:00 | Emma: seguridad. EmerPG: volumen y prueba en celulares. Felvill: Perseguidor y respaldos. EEY TM: "bajo el capó" y pulido. |
| **19:00** | **Punto de control 2** (20 min): demo completa en la versión desplegada, con modelo real, desde un celular. Aquí se decide el plan B. |
| 19:00–20:00 | Cena. |
| 20:00–23:00 | Solo errores. Felvill: README. EEY TM: capturas. Ensayo del guion. |
| **23:00** | **Congelamos el código.** Llamada de 10 min. Después solo entra un arreglo crítico con dos aprobaciones. |
| 23:00–07:00 | **Dormir.** Nadie hace push. |
| Sáb 07:00–07:30 | Prueba rápida de la versión desplegada. Cargar los invitados de la demo. |
| 07:30–09:30 | Grabar el video sobre la versión desplegada. |
| 09:30–10:30 | EEY TM edita. Felvill: gráfica de estrellas (star history) y capturas en el README. Emma: última revisión de secretos. |
| 10:30–11:00 | Lista de la sección 6, entre todos. |
| **11:00** | **Entregar.** De 11:00 a 12:00 es colchón; no se usa para agregar cosas. |

**Plan B.** Si a las 19:00 la demo completa no corre, se corta en este orden:
1. Modelos `.glb` (queda la animación de respaldo que ya existe).
2. Los otros tres modelos y cualquier pulido visual.
3. Panel Deska sin red (+3).
4. Modo personal (queda solo comercial).
5. Gráfica de estrellas del README.

No se cortan: despliegue, modelo real, confirmaciones, Perseguidor y video.

## 4. Flujo de trabajo en Git

- Una rama por persona y tarea: `felvill/llm-real`, `emma/modo`, `emer/deploy`, `eey/selector`.
- PRs chicos hacia `main`, de menos de ~200 líneas. Antes de abrirlo: `git pull origin main` y probar en local.
- Revisiones en menos de 15 minutos: Felvill ↔ Emma para backend, EmerPG ↔ EEY TM para web y despliegue. Felvill fusiona con squash.
- No se hace push directo a `main` ni `--force`.
- **Nunca subir `.env`.** El `.gitignore` ya lo cubre; revisa `git status` antes de cada commit. Las claves van solo en Railway y Vercel.
- Si una clave se filtra, se revoca de inmediato y se avisa en Discord.

## 5. Guion del video (~2 min; verificar el límite exacto)

| Seg | Qué se ve | Qué se dice | Rúbrica |
|---|---|---|---|
| 0–12 | Ana con el celular lleno de chats sin respuesta | "Cada invitado que no confirma te cuesta unos mil pesos." | Utilidad 20 |
| 12–25 | Formulario. Ana escribe: XV de Sofía, 14 de febrero, 7 pm, Salón Jardín Real, Guadalajara, noche de estrellas, azul marino y dorado, **con álbum de fotos**. Elige "Uso comercial". | "Ana no chatea: lo describe una vez." | Agentes 25 |
| 25–50 | Los 6 agentes en vivo; el Buscador muestra estrellas y licencias de GitHub | "Seis agentes trabajan solos." | Agentes 25 |
| 50–62 | Acercamiento al Revisor: immich (AGPL-3.0) excluida, con su razón | "El Revisor descarta lo que no se puede vender y explica por qué." | Originalidad 15 |
| 62–80 | Invitación publicada: 3D, cuenta regresiva, mapa, calendario | "Una URL real, en menos de dos minutos." | Resultado 30 |
| 80–95 | Un invitado confirma desde otro celular: confeti y pase QR | "Los invitados confirman con un toque." | Resultado 30 |
| 95–112 | Panel: totales. Ana toca "Perseguir pendientes" y se abre WhatsApp con el mensaje listo | "El Perseguidor escribe un recordatorio para cada pendiente." | Agentes + Utilidad |
| 112–120 | Panel dentro de Deska y el logo | "OpenMeld: hoy invitaciones, mañana cualquier herramienta." | Bono +10 |

La descripción de Ana **debe mencionar fotos o álbum**. Según `catalog.json`, immich solo entra al pedido con esas palabras, y sin ellas el Revisor no tiene nada que excluir.

## 6. Definición de terminado

- [ ] La URL pública abre desde un celular con datos móviles.
- [ ] `/api/health` devuelve `modo_prueba: false`.
- [ ] De la descripción a la invitación en menos de 2 minutos, tres veces seguidas.
- [ ] Confirmar desde un segundo celular actualiza el panel.
- [ ] "Perseguir pendientes" abre WhatsApp con el mensaje correcto.
- [ ] Sin errores en la consola del navegador.
- [ ] Repo público, sin `.env` ni claves en el historial.
- [ ] README con descripción, capturas, cómo correrlo, URL de la demo y créditos de licencias.
- [ ] Paneles Deska enviados (estado: verificar).
- [ ] Video subido y visible en una ventana de incógnito.
- [ ] Formulario enviado antes de las 11:00, con captura del acuse en Discord.

## 7. Riesgos y respaldo

| Riesgo | Respaldo |
|---|---|
| La clave falla o se acaba la cuota | Bajar a `claude-haiku-5-5` con la variable `OPENMELD_MODEL`. Segunda clave lista (Emma, Gemini). Último recurso: los respaldos fijos de cada agente, que ya existen. |
| `messages.parse` falla con el modelo real | Felvill lo prueba antes de las 13:30. Si falla, pedir JSON en texto y validarlo con Pydantic. |
| El despliegue falla | Render para la API. Último recurso: correr en local con un túnel (ngrok) durante la grabación. |
| Un redespliegue borra los datos | Usar el volumen y no redesplegar después del sábado 07:00. |
| Deska tarda en revisar | Mostrar el panel en modo local en el video y entregar la carpeta en el repo. |
| No hay API de WhatsApp | Ya resuelto con enlaces `wa.me`; decirlo tal cual en el video. |
| GitHub limita las consultas | `GITHUB_TOKEN`; si no, se usa `licencia_conocida` del catálogo. |
| Alguien desaparece | Relevos: Felvill ↔ Emma, EmerPG ↔ EEY TM. Cada quien deja su estado en Discord en cada punto de control. |
