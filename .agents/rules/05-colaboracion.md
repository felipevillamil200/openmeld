---
trigger: model_decision
description: "Aplicar al colaborar con el equipo, editar Git, preparar commits/PR, resolver conflictos, cambiar alcance o actualizar documentación."
---
# Colaboración y control de versiones
- Abre el repo raíz y revisa rama, `git status --short`, cambios existentes y docs vigentes antes de editar. No cambies de rama si hay modificaciones que puedan perderse; no sobrescribas ni reviertas trabajo ajeno. No uses reset duro, clean destructivo o force push.
- Trabaja en la rama asignada por el equipo; si no existe, propone una rama temática. No hagas commit, push, merge o despliegue sin autorización correspondiente. No toques archivos de otro responsable sin coordinación. El reparto de `docs/historial/` puede ser antiguo: confirma asignaciones actuales si hay conflicto.
- Mantén cambios pequeños y verificables. No mezcles refactor general, frontend, base de datos y agentes en un solo cambio. Evita renombrado masivo; usa OpenMeld en UI y documentación nuevas, coordina la corrección de nombres heredados.
- Si cambia un contrato API/SSE, dependencia, arquitectura, proveedor, persistencia, nueva vertical o conector, explica consecuencias y pide revisión; registra ADR propuesto. Actualiza la documentación de comportamiento y estado con evidencia; conserva antecedentes.
- Antes de entregar, revisa diff, ejecuta comprobaciones pertinentes y verifica que no se incluyan `.env`, tokens, datos privados, dependencias generadas ni builds innecesarios. Reporta qué quedó fuera y por qué.
