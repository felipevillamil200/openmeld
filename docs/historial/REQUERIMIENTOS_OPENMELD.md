# Requerimientos de OpenMeld (Deskathon 2026)

> Documento vivo. Si algo cambia, se cambia aquí primero y luego en el código.

## 1. Qué es

OpenMeld es una plataforma donde cualquier persona describe lo que quiere crear y un equipo de agentes
lo arma combinando proyectos de código abierto, revisa que sus licencias permitan usarlos y lo publica
listo para usar.

**Primer caso (el de la demo): invitaciones interactivas para eventos** — bodas, XV años, bautizos y
cumpleaños — con confirmación de asistencia y recordatorios. Las páginas de negocio, menús y tiendas
quedan como siguiente paso de la plataforma.

## 2. Por qué este caso

- El diseño de una invitación ya es barato (Canva gratis, plantillas desde ~79 MXN en Mercado Libre).
- Lo que de verdad le cuesta al anfitrión es **confirmar quién va**: perseguir invitados uno por uno.
- Una boda en México cuesta ~155 mil pesos para ~146 invitados (~1,000 pesos por persona, informe del
  sector citado por Milenio). Cada invitado mal contado es dinero perdido.
- En 2024 se registraron 486,645 matrimonios en México (INEGI, EMAT), más XV años, bautizos, etc.

Frase del pitch: **«Cada invitado que no confirma te cuesta unos mil pesos. Nuestros agentes persiguen
las confirmaciones por ti.»**

## 3. La historia de la demo (2 minutos)

1. Ana escribe: *«Quiero la invitación para los XV de mi hermana Sofía, el 14 de febrero a las 7 pm en
   el Salón Jardín Real, Guadalajara. Tema: noche de estrellas, colores azul marino y dorado.»*
2. Se ven los agentes trabajando en vivo: entienden el pedido, eligen piezas de código abierto con
   datos reales de GitHub, revisan licencias, diseñan y publican.
3. Sale una URL con la invitación en 3D animada, cuenta regresiva, mapa y botón de confirmar.
4. Ana pega su lista de invitados. Varios confirman desde el celular (confeti + pase QR).
5. Ana toca «Perseguir pendientes»: el agente prepara un recordatorio personalizado por WhatsApp para
   cada invitado que no ha respondido.
6. El panel muestra confirmados, pendientes, acompañantes y restricciones de comida, listo para el salón.

## 4. Qué entra (MVP)

| # | Requisito | Agente | Dueño |
|---|---|---|---|
| R1 | Formulario de descripción (no chat) con ejemplos | — | EEY TM |
| R2 | Interpretar la descripción a datos estructurados del evento | Intérprete | Felvill |
| R3 | Elegir plantilla y módulos de un **catálogo curado**, justificando con datos vivos de GitHub (licencia, estrellas, último commit) | Buscador | Felvill |
| R4 | Revisar licencias: permisiva = se puede vender; copyleft o desconocida = se avisa o se bloquea | Revisor | Emma |
| R5 | Escribir textos y paleta de la invitación | Diseñador | Felvill |
| R6 | Publicar la invitación en una URL real y verificar que responde | Publicador / Verificador | EmerPG |
| R7 | Página pública de la invitación: 3D, cuenta regresiva, lugar con mapa, agregar al calendario, confirmar | — | EEY TM |
| R8 | Confirmación de invitados: asiste sí/no, acompañantes, restricciones, pase QR | — | EmerPG + EEY TM |
| R9 | Panel del anfitrión: lista de invitados, confirmados, pendientes, totales | — | EEY TM |
| R10 | Recordatorios a pendientes como enlaces de WhatsApp listos para enviar | Perseguidor | Felvill |
| R11 | Progreso de los agentes en vivo en la web (SSE) | — | Felvill + EEY TM |
| R12 | Panel de Deska (+7) y acciones para otros agentes (+3) | — | EEY TM |

## 5. Qué NO entra

- Buscar en todo GitHub o combinar código de repos arbitrarios (es la visión, no la demo).
- Cuentas de usuario y contraseñas (el enlace del panel funciona como llave).
- Pagos.
- La API oficial de WhatsApp (la aprobación de Meta tarda días): usamos enlaces `wa.me` listos.
- Chat. El usuario describe una vez; los agentes trabajan.

## 6. Cuándo está terminado

De la descripción a una URL funcionando con confirmaciones reales y recordatorios listos, **sin tocar
nada a mano**, en menos de 2 minutos.

## 7. Seguridad mínima

- La clave del modelo vive solo en `.env` (nunca en el repo; `.gitignore` lo cubre).
- La página pública de la invitación no expone la lista de invitados.
- El panel del anfitrión se abre con un id largo aleatorio (no adivinable).
- Solo se usan piezas del catálogo con licencia revisada.

## 8. Modelo de negocio (para el pitch)

- **Gratis:** invitación + confirmaciones, con marca pequeña (cada invitación es publicidad a ~150 personas).
- **Completa, ~299–499 MXN por evento:** recordatorios, conteo, mesas, pase QR, lista para el salón.
- **Premium 3D, ~999 MXN o más:** plantilla 3D animada a la medida.
- **B2B:** suscripción para diseñadores y organizadores que ya venden invitaciones.
- Costo por evento: recordatorios ~3.60 USD (150 invitados × 3 mensajes de utilidad de WhatsApp);
  IA en centavos.

## 9. Calendario

| Cuándo | Qué |
|---|---|
| Vie 13:00 | Catálogo curado con licencias revisadas |
| Vie 14:00 | Agentes y API funcionando en local |
| Vie 18:00 | Todo integrado y desplegado; panel de Deska enviado a revisión |
| Vie 22:00 | **Producto congelado**: solo se corrigen errores |
| Sáb 08:00 | Video (máx. 2 min) |
| Sáb 11:00 | Entrega (cierre 12:00, hora de México) |

## 10. Rúbrica y cómo la cubrimos

| Criterio | Pts | Cómo |
|---|---|---|
| Resultado de punta a punta | 30 | URL real + confirmaciones reales + recordatorios |
| Los agentes hacen el trabajo | 25 | 6 agentes con salidas verificables, visibles en vivo |
| Utilidad para el consumidor | 20 | Cualquier familia organiza eventos |
| Originalidad | 15 | Agentes que persiguen confirmaciones + revisión de licencias + 3D propio |
| Video y descripción | 10 | La historia de Ana en 2 minutos |
| Deska | +10 | Panel comunitario (+7) y acciones para otros agentes (+3) |
