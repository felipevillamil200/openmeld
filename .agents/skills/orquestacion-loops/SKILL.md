---
name: orquestacion-loops
description: "Orquestación de tareas complejas con roles (Orquestador, Planificador, Ejecutores, Validador) y ciclos de corrección acotados. Activar en cambios multi-archivo o integración backend/frontend."
---

# Orquestación y Loops de Validación

Basado en [docs/guias/IA_docs_ADRs_AGENTS.md](../../docs/guias/IA_docs_ADRs_AGENTS.md) (§5, §6 y §10).

## Flujo de ejecución
1. **Orquestador:** Divide el objetivo en subtareas independientes y define criterios de aceptación medibles antes de editar.
2. **Planificador:** Inspecciona el código afectado y propone el cambio mínimo viable (sin sobreingeniería).
3. **Ejecutores:** Implementan bloques independientes (ej. backend vs. frontend) respetando contratos API/SSE existentes.
4. **Validador:** Comprueba con herramientas reales (`npm run build`, pruebas backend, Playwright, linters), nunca asumiendo que funciona sin ejecutarlo.

## Regla de Loops
- Si la validación falla: identifica la causa exacta con evidencia, corrige y vuelve a validar.
- Límite operativo por defecto: **máximo 3 ciclos** de corrección por tarea antes de reportar el bloqueo con evidencia al usuario/equipo.
