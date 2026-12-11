---
trigger: model_decision
description: "Aplicar al diseñar o modificar frontend, React, Vite, TypeScript, shadcn/ui, temas, componentes, pantallas y experiencia de usuario."
---
# Frontend y sistema visual
Lee `docs/ui/README.md`, `docs/ui/componentes-y-temas.md` y el ADR vigente. El equipo aprobó shadcn/ui; no presupongas que ya está instalado. Inspecciona `frontend/package.json`, lockfile, configuración, CSS, rutas y componentes. No migres todo el frontend de una vez ni sustituyas el código existente por un starter.

## Diseño primero
- Revisa bloques y ejemplos oficiales de shadcn/ui (`https://ui.shadcn.com/blocks`, `/examples/dashboard`, `/docs/components`, `/themes`). Reutiliza los componentes existentes; instala/copia solo los que falten, con la configuración compatible de Vite y el gestor del repo. No agregues otra biblioteca visual sin aprobación.
- Define referencias, layout, estados y tema antes de implementar una pantalla nueva o un rediseño amplio. Usa el tema base definido en `docs/ui/componentes-y-temas.md` (`Neutral / Zinc` de `shadcn/ui` por defecto) sin inventar paletas paralelas ni imponer un logo propio sin aprobación.
- Mantén un sistema único de variables CSS/tokens para temas; componentes compartidos, espaciado y tipografía consistentes. Estados activos como pastilla uniforme redondeada y contrastante, sin bordes decorativos de un solo lado (regla UI aprobada).
- Usa controles accesibles, foco visible, navegación por teclado, etiquetas, contraste y diseño responsive. Considera carga, vacío, error, éxito, deshabilitado, desconexión y reintento. Evita adornos, animaciones costosas y paneles técnicos innecesarios.

## Flujo del MVP (adaptar al contrato existente, no inventar rutas)
1. Inicio: idea del negocio, requisitos y opciones personal/comercial si el backend las admite.
2. Descubrimiento: proyectos base reales de GitHub, metadatos, ventajas/limitaciones, licencia y exclusiones. Mostrar fuente y razón, no inventar estrellas o permisos.
3. Selección: aprobación explícita del usuario; no habilitar opciones excluidas ni eludir `/approve`.
4. Adaptación y construcción: progreso de agentes mediante SSE existente; distinguir modo sin clave, ejecución real, errores y reconexión. No presentar eventos simulados como reales.
5. Validación y entrega: estado por prueba, evidencia, advertencias, vista previa, informe y ZIP cuando el backend confirme disponibilidad. Indicar qué falta para producción y siguiente ruta de desarrollo.

## Integración y verificación
- Lee contratos FastAPI y cliente existente; no cambies endpoints, eventos SSE o modelos desde frontend sin coordinar. Si backend no está listo, usa fixtures explícitamente marcados solo en desarrollo y sustituye al integrar.
- Ejecuta los scripts de build/lint/test declarados en `package.json` que correspondan. Revisa navegador en escritorio y móvil, flujo feliz y errores. Captura evidencia si es posible. Documenta decisiones y referencias en `docs/ui/`.
