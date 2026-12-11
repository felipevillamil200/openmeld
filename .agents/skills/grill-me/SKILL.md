---
name: grill-me
description: "Entrevista corta y estructurada para aclarar requisitos, alcance, restricciones y criterios de aceptación antes de diseñar o programar. Activar cuando un pedido sea ambiguo o involucre decisiones de arquitectura/UI."
---

# Grill Me — Aclaración de Requisitos

Basado en [docs/guias/IA_docs_ADRs_AGENTS.md](../../docs/guias/IA_docs_ADRs_AGENTS.md) (§1.2 y §4.2) y el enfoque de `mattpocock/skills`.

## Cuándo aplicarla
- Al iniciar una funcionalidad nueva, cambio de alcance o pantalla compleja.
- Cuando falten definiciones clave que afecten contratos API, seguridad, diseño o criterios de aceptación.

## Procedimiento
1. **Inspecciona primero:** Lee `AGENTS.md`, `docs/ESTADO.md`, el ADR vigente y el código afectado antes de preguntar. No preguntes lo que ya está respondido en el repo.
2. **Pregunta solo lo bloqueante:** Formula 2 a 5 preguntas concretas (con recomendación por defecto cuando aplique) sobre:
   - Resultado esperado y flujo principal.
   - Qué queda explícitamente fuera de alcance.
   - Restricciones técnicas, de datos o de seguridad.
   - Cómo se verificará en local que está listo.
3. **Documenta el acuerdo:** Si la decisión cambia arquitectura, contratos o alcance del MVP, regístrala en un ADR nuevo dentro de `docs/adr/` antes de implementar.
4. **Avanza en cambios menores:** Si la duda es menor y reversible, explicita la suposición y continúa sin frenar el flujo.
