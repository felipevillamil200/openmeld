# Aplicación OpenMeld — ruta /inicio

La portada comercial ahora vive en `/`; esta pantalla conserva el formulario y el flujo existente.

## Alcance y criterios de aceptación
- Solo la landing: no modificar otras pantallas, endpoints, agentes ni SSE.
- Mantener api.crear(descripcion, modo), navegación a /proyecto/:id, errores, ejemplos y bloqueo de doble envío.
- Mensaje de startup: antes de programar, descubre. No prometer ahorros medidos ni soporte de categorías fuera del MVP de tiendas.
- Diseño Neutral, Geist y componentes shadcn/ui Button, Card, Badge ya instalados.
- Propuesta visual reversible: cabecera, formulario visible temprano, comparación de enfoques, cuatro etapas y CTA final. Icono genérico existente; marca definitiva pendiente de aprobación.
- Selector personal/comercial en pastilla uniforme, teclado, foco visible y diseño responsive.

## Metodología
Se leyeron las cuatro skills locales: grill-me (alcance ya definido; no hay dudas bloqueantes), ui-pro-max, impeccable-no-slop y orquestacion-loops. Roles aplicados como fases de trabajo: coordinación, planificación, implementación y verificación; no se afirma que se hayan lanzado subagentes independientes. Máximo tres correcciones por tarea.

## Validación
- `cd frontend && npm run build`: aprobado (TypeScript y Vite).
- `python frontend/tests/landing_smoke.py` con Vite activo: aprobado en Chromium, escritorio 1440x900 y móvil 390x844. Sin desbordamiento horizontal; CTA visible en escritorio; ejemplos, selector, error y reintento, payload y navegación verificados.
- La API fue interceptada durante las pruebas: no se crearon proyectos reales ni se consumieron tokens del modelo. La integración end-to-end con el motor real y la aprobación estética del equipo siguen pendientes.
