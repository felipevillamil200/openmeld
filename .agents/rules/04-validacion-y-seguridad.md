---
trigger: model_decision
description: "Aplicar al ejecutar pruebas, construir repositorios externos, corregir fallos, revisar seguridad, licencias, presupuestos, entrega o preparar demo."
---
# Validación y seguridad
- Define criterios de aceptación antes de tocar código. Primero reproduce el fallo o registra línea base; después prueba el cambio y regresiones. Usa herramientas reales, no el juicio del modelo como sustituto de resultados.
- Respeta el motor de validación vigente: instalación controlada (`npm install --ignore-scripts` en el flujo documentado), ESLint, build, npm audit, prueba de humo, Playwright; Semgrep/Trivy si están instalados. Inspecciona scripts y entorno antes de ejecutarlos. Registra éxito, fallo, omitida y razón por separado; no conviertas ausencia de herramienta en aprobado.
- Código remoto: repos previamente evaluados, versión/commit registrado, entorno aislado con permisos mínimos, sin secretos ni socket Docker, límites de CPU/memoria/tiempo y red restringida. La ejecución local no es aislamiento fuerte. Si no hay sandbox seguro, limita la prueba a fixtures/repos confiables autorizados; no ejecutes arbitrarios en host. No habilites scripts de instalación sin revisión y aprobación.
- Si una adaptación de IA rompe la construcción, conserva evidencia y permite reversión al último estado válido según Tester, sin descartar trabajo ajeno. Limita ciclos y consumo; si falla, entrega estado parcial explícito, no manipules las pruebas para pasar.
- Protege claves, datos, rutas de archivos y artefactos de terceros; no leas, imprimas ni subas secretos. Controla acceso a artefactos, traversal, entradas no confiables y límites. No presentes un prototipo funcional como apto para producción.
- Para la demo de tienda, comprueba flujo idea → búsqueda → evaluación → aprobación → adaptación → build → navegación y carrito → informe y ZIP. Verifica la marca y catálogo cuando sean parte del criterio. El estado reporta que el catálogo base usa dummyjson y existen vulnerabilidades del proyecto original: informa, no las ocultes.
- `docs/ESTADO.md` reporta local sin IA real probado, Docker sin probar, proveedores sin clave y Vercel sin token. Revalida lo que toques y actualiza estado con fecha, modo, comandos y resultados. No afirmar despliegue o modelo real probado sin evidencia.
