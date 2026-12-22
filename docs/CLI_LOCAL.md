# OpenMeld CLI local

OpenMeld puede continuar proyectos desde cualquier IDE que tenga acceso a una terminal. El CLI usa el mismo almacenamiento local persistente que la aplicación web; no abre una API pública ni requiere MCP. Para usar proyectos es obligatorio iniciar sesión con GitHub; solo `doctor` funciona sin sesión.

## Inicio de sesión obligatorio

Antes de consultar o continuar proyectos:

```powershell
openmeld login
openmeld auth status --json
```

La autorización abre el flujo oficial de GitHub y la sesión se guarda cifrada en este equipo. El CLI nunca imprime ni guarda el token en `.openmeld/project.json`. Si no hay sesión, los comandos de proyectos se detienen y muestran `Debes iniciar sesión con GitHub`.

## Uso rápido

Desde la raíz del proyecto:

```powershell
python .\openmeld_cli.py doctor --json
python .\openmeld_cli.py projects --json
python .\openmeld_cli.py resume <project_id> --json
```

En Windows también están disponibles `openmeld.cmd` y `openmeld.ps1`. En Linux/macOS usa `scripts/openmeld`. Para invocar `openmeld` desde cualquier carpeta, agrega la raíz de OpenMeld o `scripts/` al PATH.

## Vincular una carpeta a un proyecto

```powershell
python .\openmeld_cli.py init <project_id>
python .\openmeld_cli.py resume --json
```

El primer comando crea `.openmeld/project.json` en la carpeta actual. Ese archivo solo contiene el ID del proyecto; no guarda claves ni credenciales.

## Comandos para agentes

| Comando | Uso |
|---|---|
| `openmeld doctor --json` | Comprueba el almacén y el entorno local |
| `openmeld projects --json` | Lista proyectos activos |
| `openmeld status ID --json` | Devuelve estado, etapa y siguiente acción |
| `openmeld resume ID --json` | Devuelve requisitos, repositorios, plan y últimos eventos |
| `openmeld resume --json` | Usa el proyecto vinculado a la carpeta actual |
| `openmeld models ID --json` | Devuelve los modelos elegidos por rol |
| `openmeld events ID --json` | Devuelve los últimos eventos |
| `openmeld watch ID` | Observa el estado y los eventos en tiempo real hasta terminar |
| `openmeld trash --json` | Lista proyectos recuperables |

## Ver el progreso en tiempo real

La web y el CLI leen el mismo proyecto guardado. Puedes dejar la interfaz abierta y, desde tu IDE, ejecutar:

```powershell
openmeld watch <project_id>
# o, si la carpeta ya está vinculada:
openmeld watch
```

El comando muestra cada actualización nueva y termina cuando el proyecto queda listo, pausado o con error. Con `--json` emite una línea JSON por actualización para que Antigravity, Codex, VS Code, Cursor u otro agente pueda leerla sin depender de la interfaz.

## Instrucción para un IDE

> Ejecuta `openmeld projects --json`. Localiza mi proyecto, ejecuta `openmeld resume <id> --json`, revisa la siguiente acción y continúa solo después de mostrarme qué vas a hacer.

Esta primera entrega es de consulta segura: el agente puede leer el contexto sin modificar el proyecto accidentalmente. Las operaciones mutantes se agregarán con confirmación explícita.
