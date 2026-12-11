# Páginas públicas de OpenMeld

- Mantener la portada aprobada en /; /inicio conserva el formulario y el contrato API.
- /nosotros: misión, principios, Deskathon y visión. /precio: propuesta de créditos sin tarifas ni checkout inventados. /blog: adaptaciones editoriales de la Wiki y release publicados el 11 dic 2026, con enlaces a originales. /faq: dudas frecuentes sobre el MVP.
- Header/footer reutilizables; navegación responsive con estado activo en pastilla. Neutral, Geist, shadcn/ui existentes.
- Fuera de alcance: autenticación, cobros, blog CMS, nuevos endpoints, cambios a otras pantallas o despliegue.
- Criterios de aceptación: rutas accesibles desde header/footer, títulos correctos, CTA de inicio, artículos y FAQ funcionales, sin desbordamiento móvil, build y smoke test.
- Las tarifas, paquetes y cobros siguen pendientes de definición del equipo; no se presenta una oferta comercial activa.

- `/nosotros` incluye una sección de equipo con los cuatro perfiles GitHub indicados por el propietario: felipevillamil200, eeytm, emanuup y emersonrodriguez1455-lang. Avatares públicos con iniciales como respaldo; no se asignan cargos sin confirmación.

## Verificación
- `npm run build` en frontend: aprobado.
- `python frontend/tests/landing_smoke.py`: aprobado (API interceptada, sin consumir tokens).
- `python frontend/tests/public_pages_smoke.py`: aprobado en 1440x900 y 390x844: rutas, navegación activa, artículos, FAQ, CTA y ausencia de desbordamiento horizontal. Revisión estética humana pendiente.
