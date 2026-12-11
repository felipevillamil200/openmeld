# Componentes, Bloques y Temas (`shadcn/ui`)

Guía rápida para mantener consistencia visual en `frontend/` (React + Vite + TypeScript) reutilizando la base de `shadcn/ui`.

## 1. Principios de interfaz
- **Reutilizar antes de crear:** Antes de diseñar un layout o control nuevo, revisar [Bloques prediseñados](https://ui.shadcn.com/blocks) y [Ejemplos de Dashboard](https://ui.shadcn.com/examples/dashboard).
- **Consistencia de componentes:** Usar los primitivos estándar de [Componentes](https://ui.shadcn.com/docs/components) (botones, tarjetas, diálogos, tabs, inputs, badges, tablas).
- **Sistema de color único:** Usar por defecto el tema base **Neutral / Zinc** de [Temas y colores](https://ui.shadcn.com/themes) mediante variables CSS (con soporte claro/oscuro estándar de `shadcn/ui`), sin mezclar paletas ad-hoc ni colores inventados. Si el equipo decide cambiar el tema para la demo, actualizar esta línea primero.
- **Estados activos limpios:** Botones, pestañas y enlaces de navegación activos deben verse como una pastilla uniforme con fondo homogéneo, esquinas redondeadas y texto/icono contrastante (evitar barras o bordes decorativos en un solo lado).

## 2. Estado en `frontend/` y flujo para nuevas vistas
`frontend/` ya tiene instalado **Tailwind CSS v4** (`@tailwindcss/vite`) y **`shadcn/ui`** (`components.json`, `src/lib/utils.ts` y `src/components/ui/button.tsx`).

1. Identificar el bloque o dashboard base más cercano en `shadcn/ui`.
2. Agregar solo los componentes necesarios desde `frontend/` con:
   ```bash
   npx shadcn@latest add <componente>
   ```
3. Aplicar las variables del tema elegido y validar en local (`npm run dev` y `npm run build` en `frontend/`).
