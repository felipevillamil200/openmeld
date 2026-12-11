---
trigger: model_decision
description: "Aplicar al iniciar tareas, aclarar requisitos, planificar, documentar, coordinar agentes o controlar iteraciones y tokens."
---
# Metodología del hackathon
Fuente: `docs/guias/IA_docs_ADRs_AGENTS.md` (secciones 1, 3–8 y 10). Lee solo lo necesario. El ADR vigente prevalece para decisiones concretas del proyecto.

- Grill Me / aclaración: inspecciona primero docs y código; pregunta solo lo que no se pueda resolver y afecte aceptación, diseño, seguridad o integración. No repitas preguntas respondidas. Para cambios reversibles menores, explicita la suposición y avanza.
- Antes de implementar, define resultado, entradas/salidas, restricciones, alcance excluido, plan pequeño y pruebas medibles. Si es UI, revisa referencias, sistema visual, prototipo y aprobación; no improvises pantallas independientes.
- Documenta en `docs/`; registra decisiones arquitectónicas significativas en un ADR nuevo con contexto, alternativas, decisión, consecuencias y estado (propuesto hasta aprobación). No modifiques un ADR aceptado para fingir aprobación retroactiva. `AGENTS.md` es un mapa, no un manual duplicado.
- Orquestador: distribuye tareas, controla dependencias y presupuesto. Planificador: investiga y propone el cambio mínimo. Ejecutores: reutilizan e implementan tareas independientes en paralelo solo si el entorno lo permite. Validador: verifica criterios y riesgos con pruebas reales. No confundas estos roles de desarrollo con agentes del producto.
- Para cada fallo: identificar causa con evidencia, corregir, repetir prueba relevante. Por defecto máximo 3 ciclos de corrección por tarea (propuesta operativa de esta configuración, no límite oficial del hackathon); si existe otro límite aprobado, respétalo. No repitas idénticas llamadas ni ocultes fallos. Antes de consumir presupuesto adicional significativo, solicita aprobación.
- Si hay selección de modelos disponible, reserva más razonamiento para decisiones y validación; usa opciones económicas para trabajo rutinario sin cambiar el proveedor de la aplicación. Mide consumo solo si hay telemetría; no inventes cifras.
- Termina con cambios, evidencia, pendientes y siguiente paso; actualiza documentación afectada. No conviertas recomendaciones de la guía en requisitos técnicos nuevos sin aprobación.
