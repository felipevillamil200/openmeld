---
name: impeccable-no-slop
description: "Refinamiento visual y auditoría anti-cliché (Impeccable + Better UI + No AI Slop). Activar al revisar o pulir cualquier interfaz en frontend/ para asegurar acabado profesional y consistente."
---

# Impeccable & No AI Slop — Calidad Visual

Basado en [docs/guias/IA_docs_ADRs_AGENTS.md](../../docs/guias/IA_docs_ADRs_AGENTS.md) (§4.4) y [docs/ui/componentes-y-temas.md](../../docs/ui/componentes-y-temas.md).

## Reglas de auditoría visual
1. **Cero clichés de IA:**
   - Prohibido agregar rayitas o barras decorativas laterales (`border-left` / `border-right`) ni efectos partidos bicolor en botones, pestañas o enlaces activos.
   - Todo estado activo debe ser una **pastilla uniforme y limpia**: fondo homogéneo, esquinas redondeadas suaves y texto/icono de alto contraste.
2. **Tipografía y espaciado consistentes:**
   - Mantén escala clara entre títulos, subtítulos, cuerpo y metadatos; evita tarjetas sobrecargadas o relleno decorativo sin función.
3. **Contraste y accesibilidad:**
   - Foco visible en controles interactivos, contraste legible en claro/oscuro y etiquetas claras en formularios.
4. **Fidelidad de datos:**
   - Muestra solo estados, métricas y eventos reales del backend (sin badges o contadores simulados como si fueran reales).
