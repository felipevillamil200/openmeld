---
name: ui-pro-max
description: "Diseño y construcción de interfaces de alto nivel en React + Tailwind CSS v4 + shadcn/ui. Activar al crear nuevas pantallas, dashboards, flujos de usuario o rediseños en frontend/."
---

# UI Pro Max — Arquitectura Visual con `shadcn/ui`

Basado en [docs/ui/README.md](../../docs/ui/README.md), [docs/ui/componentes-y-temas.md](../../docs/ui/componentes-y-temas.md) y [docs/guias/IA_docs_ADRs_AGENTS.md](../../docs/guias/IA_docs_ADRs_AGENTS.md) (§2–4).

## Referencias oficiales
- Bloques y dashboards: `https://ui.shadcn.com/blocks` · `https://ui.shadcn.com/examples/dashboard`
- Componentes y temas: `https://ui.shadcn.com/docs/components` · `https://ui.shadcn.com/themes`

## Procedimiento
1. **Verifica lo existente:** Revisa `frontend/package.json`, `frontend/components.json` y `frontend/src/components/ui/` antes de instalar algo nuevo.
2. **Reutiliza `shadcn/ui`:** Instala solo los primitivos necesarios con `npx shadcn@latest add <componente>` desde `frontend/`. No agregues otra librería visual.
3. **Jerarquía y estados completos:** Diseña pensando en escritorio y móvil, cubriendo estado de carga, vacío, error, éxito y deshabilitado.
4. **Tema único:** Usa las variables CSS del tema base (`Neutral / Zinc`) definidas en `frontend/src/styles.css` sin colores ad-hoc.
5. **Verifica en local:** Ejecuta `npm run build` en `frontend/` y revisa la vista en navegador (`npm run dev`).
